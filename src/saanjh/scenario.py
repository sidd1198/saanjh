"""Read half-hour samples and evaluate one peak without filling other intervals."""

import csv
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from io import StringIO
from pathlib import Path

from pydantic import Field

from .config import FEEDER, LABEL, LIMIT_KW, LOAD_W, WINDOW, ZONE, Event, Settings, Validated
from .dispatch import dispatch
from .household import Home, battery_kwh


class Sample(Validated):
    time: str = Field(pattern=r"^(?:[01]\d|2[0-3]):(?:00|30)$")
    kw: int = Field(ge=0)


def baseline(path: Path) -> tuple[Sample, ...]:
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ["time", "baseline_kw"]:
            raise ValueError("Expected time,baseline_kw")
        rows = tuple(Sample(time=row["time"], kw=int(row["baseline_kw"])) for row in reader)
    expected = [f"{h:02}:{m:02}" for h in range(17, 24) for m in (0, 30)]
    if [s.time for s in rows] != expected:
        raise ValueError("Expected half-hourly samples from 17:00 through 23:30")
    return rows


@dataclass(frozen=True)
class Snapshot:
    time: str
    peak_kw: int
    limit_kw: int
    enrolled: int
    skipped: int
    charge_pct: float
    eligible: int
    selected: tuple[str, ...]
    required_kw: int
    available_kw: float
    dispatched_kw: float
    after_kw: float
    remaining_kw: float
    lowest_pct: float | None
    battery_kwh_per_selected_home: float | None


def simulate(
    samples: Sequence[Sample],
    *,
    enrolled: int = 700,
    skip_count: int = 0,
    charge_pct: float = 100,
    limit_kw: int = LIMIT_KW,
    extra_skips: Sequence[str] = (),
) -> Snapshot:
    settings = Settings(
        enrolled=enrolled, skip_count=skip_count, charge_pct=charge_pct, limit_kw=limit_kw
    )
    if settings.skip_count > settings.enrolled:
        raise ValueError("Skips exceed enrollment")
    peak = max(samples, key=lambda s: s.kw)
    event = Event()
    ids = [f"H-{i:04}" for i in range(1, enrolled + 1)]
    # Bulk skips start at the highest ID so the sample can opt out separately.
    skips = set(ids[enrolled - skip_count :]).union(extra_skips)
    if not skips.issubset(ids):
        raise ValueError("Skip ID outside enrollment")
    homes = [Home(id=i, skipped=i in skips, charge_pct=settings.charge_pct) for i in ids]
    eligible = sum(home.eligible(event) for home in homes)
    gap = max(0, peak.kw - limit_kw)
    chosen = dispatch(homes, gap * 1000, event)
    supplied_w = len(chosen) * LOAD_W
    return Snapshot(
        time=peak.time,
        peak_kw=peak.kw,
        limit_kw=limit_kw,
        enrolled=enrolled,
        skipped=len(skips),
        charge_pct=settings.charge_pct,
        eligible=eligible,
        selected=tuple(h.id for h in chosen),
        required_kw=gap,
        available_kw=eligible * LOAD_W / 1000,
        dispatched_kw=supplied_w / 1000,
        after_kw=(peak.kw * 1000 - supplied_w) / 1000,
        remaining_kw=max(0, gap * 1000 - supplied_w) / 1000,
        lowest_pct=min((h.projected_pct(event) for h in chosen), default=None),
        battery_kwh_per_selected_home=battery_kwh(event) if chosen else None,
    )


def snapshot_csv(result: Snapshot) -> str:
    row = {
        "label": LABEL,
        "feeder": FEEDER,
        "timezone": ZONE,
        "eligibility_window": WINDOW,
        "selected_homes": len(result.selected),
        **asdict(result),
    }
    row["selected"] = "|".join(result.selected)
    output = StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=list(row))
    writer.writeheader()
    writer.writerow(row)
    return output.getvalue()
