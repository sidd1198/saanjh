import csv
from io import StringIO

import pytest

from saanjh.config import DEMO, Event
from saanjh.dispatch import dispatch
from saanjh.household import Home, battery_kwh
from saanjh.scenario import baseline, simulate, snapshot_csv


def test_slide_ten_and_default_peak():
    samples = baseline(DEMO)
    assert [x.kw for x in samples] == [
        1650,
        1760,
        1880,
        2000,
        2120,
        2290,
        2400,
        2330,
        2180,
        2060,
        1940,
        1820,
        1700,
        1580,
    ]
    assert [x.time for x in samples] == [
        f"{h:02}:{m:02}" for h in range(17, 24) for m in (0, 30)
    ]
    result = simulate(samples)
    assert result == simulate(baseline(DEMO))
    assert (result.time, result.peak_kw, result.limit_kw) == ("20:00", 2400, 2200)
    assert (result.required_kw, result.available_kw, result.dispatched_kw) == (200, 210, 200.1)
    assert len(result.selected) == 667
    assert (result.after_kw, result.remaining_kw) == (2199.9, 0)
    assert result.lowest_pct == pytest.approx(70.58823529)
    assert result.battery_kwh_per_selected_home == pytest.approx(0.52941176)


def test_energy_units():
    assert battery_kwh(Event(minutes=60)) == pytest.approx(0.30 / 0.85)
    assert battery_kwh(Event(minutes=90)) == pytest.approx(0.45 / 0.85)


@pytest.mark.parametrize(
    "n,skips,eligible,available,used,left",
    [
        (350, 0, 350, 105, 350, 95),
        (700, 34, 666, 199.8, 666, 0.2),
        (1000, 0, 1000, 300, 667, 0),
        (700, 700, 0, 0, 0, 200),
    ],
)
def test_sensitivity(n, skips, eligible, available, used, left):
    r = simulate(baseline(DEMO), enrolled=n, skip_count=skips)
    assert (r.eligible, r.available_kw, len(r.selected), r.remaining_kw) == (
        eligible,
        available,
        used,
        left,
    )
    assert r.dispatched_kw == used * 300 / 1000
    if not used:
        assert r.lowest_pct is None and r.battery_kwh_per_selected_home is None


def test_sample_skip_is_unique():
    samples = baseline(DEMO)
    r = simulate(samples, skip_count=33, extra_skips=["H-0001", "H-0001"])
    assert r.skipped == 34 and "H-0001" not in r.selected and r.remaining_kw == 0.2
    assert simulate(samples, skip_count=700, extra_skips=["H-0001"]).skipped == 700


def test_exact_reserve_and_below():
    floor = 60 + 100 * (0.30 * 1.5 / 0.85) / 1.8
    r = simulate(baseline(DEMO), charge_pct=floor)
    assert r.lowest_pct == pytest.approx(60)
    low = simulate(baseline(DEMO), charge_pct=floor - 0.00001)
    assert (low.eligible, low.lowest_pct, low.remaining_kw) == (0, None, 200)


@pytest.mark.parametrize(
    "change",
    [
        {"skipped": True},
        {"override": True},
        {"fault": True},
        {"telemetry_valid": False},
        {"charge_pct": None},
        {"used_today": True},
        {"charge_pct": 75},
    ],
)
def test_exclusions(change):
    assert not dispatch([Home(id="A", **change)], 1, Event())


def test_rotation_and_watt_ceiling():
    homes = [Home(id="A", monthly_events=2), Home(id="C"), Home(id="B")]
    for order in (homes, homes[::-1]):
        assert [h.id for h in dispatch(order, 301, Event())] == ["B", "C"]
        assert [h.id for h in dispatch(order, 300, Event())] == ["B"]
        assert not dispatch(order, 0, Event())


@pytest.mark.parametrize("minutes", [0, -1, 91, 60.5, True])
def test_invalid_duration(minutes):
    with pytest.raises(ValueError):
        Event(minutes=minutes)


@pytest.mark.parametrize(
    "changes",
    [
        {"skip_count": 701},
        {"skip_count": -1},
        {"enrolled": 2001},
        {"enrolled": -1},
        {"charge_pct": 101},
        {"charge_pct": -0.1},
        {"charge_pct": float("nan")},
        {"charge_pct": None},
        {"extra_skips": ["H-2001"]},
        {"limit_kw": -1},
    ],
)
def test_bad_scenarios(changes):
    with pytest.raises(ValueError):
        simulate(baseline(DEMO), **changes)


def test_bad_households_and_target():
    with pytest.raises(ValueError):
        Home(id="X", monthly_events=-1)
    with pytest.raises(ValueError):
        dispatch([Home(id="Z")] * 2, 301, Event())
    with pytest.raises(ValueError):
        dispatch([], 0.1, Event())


def test_no_overload_and_export():
    r = simulate(baseline(DEMO), limit_kw=2500)
    assert r.required_kw == r.dispatched_kw == r.remaining_kw == 0
    assert not r.selected and r.after_kw == 2400 and r.lowest_pct is None
    rows = list(csv.DictReader(StringIO(snapshot_csv(r))))
    assert len(rows) == 1 and rows[0]["label"] == "Illustrative simulation data"
    assert float(rows[0]["after_kw"]) == 2400 and rows[0]["lowest_pct"] == ""


def test_peak_is_derived(tmp_path):
    path = tmp_path / "another day.csv"
    path.write_text(DEMO.read_text().replace("19:30,2290", "19:30,2500"))
    r = simulate(baseline(path))
    assert (r.time, r.required_kw) == ("19:30", 300)
    path.write_text("time,baseline_kw\n17:00,-1\n")
    with pytest.raises(ValueError):
        baseline(path)


@pytest.mark.parametrize("contents", ["hour,kw\n17:00,10\n", "time,baseline_kw\n17:00,10\n"])
def test_wrong_columns_or_incomplete_day(tmp_path, contents):
    source = tmp_path / "bad input.csv"
    source.write_text(contents)
    with pytest.raises(ValueError):
        baseline(source)


def test_export_keeps_units_and_ids():
    row = next(csv.DictReader(StringIO(snapshot_csv(simulate(baseline(DEMO))))))
    assert row["timezone"] == "Asia/Kolkata"
    assert row["time"] == "20:00"
    assert row["label"] == "Illustrative simulation data"
    assert len(set(row["selected"].split("|"))) == int(row["selected_homes"]) == 667
    assert float(row["dispatched_kw"]) == 200.1
    assert float(row["battery_kwh_per_selected_home"]) == pytest.approx(0.52941176)
