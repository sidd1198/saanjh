"""Shared F-07 assumptions and strict scenario boundaries."""

from pathlib import Path
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

DEMO = Path(__file__).resolve().parents[2] / "data" / "demo" / "f07.csv"
LABEL = "Illustrative simulation data"
ZONE = "Asia/Kolkata"
FEEDER = "F-07"
HOMES = 2000
LOAD_W = 300
CAPACITY_KWH = 1.8
EFFICIENCY = 0.85
RESERVE_PCT = 60
LIMIT_KW = 2200
WINDOW = "19:30–21:00"
Percent = Annotated[float, Field(ge=0, le=100)]


class Validated(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True, extra="forbid", allow_inf_nan=False)


class Event(Validated):
    minutes: int = Field(default=90, gt=0, le=90)


class Settings(Validated):
    enrolled: int = Field(ge=0, le=HOMES)
    skip_count: int = Field(ge=0)
    charge_pct: Percent
    limit_kw: int = Field(ge=0)
