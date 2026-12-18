"""A home supplies only its own essential AC load."""

from pydantic import Field

from .config import CAPACITY_KWH, EFFICIENCY, LOAD_W, RESERVE_PCT, Event, Percent, Validated


def battery_kwh(event: Event) -> float:
    return (LOAD_W / 1000) * (event.minutes / 60) / EFFICIENCY


class Home(Validated):
    id: str = Field(pattern=r"^[A-Za-z0-9-]+$")
    charge_pct: Percent | None = 100
    monthly_events: int = Field(default=0, ge=0)
    used_today: bool = False
    fault: bool = False
    override: bool = False
    skipped: bool = False
    telemetry_valid: bool = True

    def projected_pct(self, event: Event) -> float | None:
        if self.charge_pct is None or not self.telemetry_valid:
            return None
        draw_pct = 100 * battery_kwh(event) / CAPACITY_KWH
        # Subtracting the exact threshold can otherwise give 59.99999999999999.
        if self.charge_pct == RESERVE_PCT + draw_pct:
            return float(RESERVE_PCT)
        return self.charge_pct - draw_pct

    def eligible(self, event: Event) -> bool:
        if self.skipped or self.override or self.fault or self.used_today:
            return False
        end = self.projected_pct(event)
        return end is not None and end >= RESERVE_PCT
