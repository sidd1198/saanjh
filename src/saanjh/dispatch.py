"""One decision for identical loads, with no intertemporal constraints."""

from collections.abc import Sequence

from .config import LOAD_W, Event
from .household import Home


def dispatch(homes: Sequence[Home], required_w: int, event: Event) -> list[Home]:
    if type(required_w) is not int or required_w < 0:
        raise ValueError("Relief must be nonnegative integer watts")
    if len({h.id for h in homes}) != len(homes):
        raise ValueError("Repeated home ID")
    eligible = sorted(
        (h for h in homes if h.eligible(event)), key=lambda h: (h.monthly_events, h.id)
    )
    count = (required_w + LOAD_W - 1) // LOAD_W
    return eligible[:count]
