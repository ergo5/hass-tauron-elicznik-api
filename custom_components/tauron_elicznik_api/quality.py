"""Merge successive eLicznik observations for one meter, channel, zone and UTC hour.

The caller supplies observations in revision order. HAN is comparison-only.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum


class Quality(Enum):
    MISSING = "missing"
    INVALID = "invalid"
    UNKNOWN = "unknown"
    ESTIMATED = "estimated"
    MEASURED = "measured"
    CORRECTED = "corrected"


@dataclass(frozen=True)
class Reading:
    """Unsigned interval energy. Import and export are separate channels."""

    value: Decimal | None
    quality: Quality

    def __post_init__(self):
        if not isinstance(self.quality, Quality):
            raise ValueError("Unsupported quality")
        if self.quality in (Quality.MISSING, Quality.INVALID):
            if self.value is not None:
                raise ValueError("Unavailable readings cannot carry energy")
        elif (not isinstance(self.value, Decimal)
              or not self.value.is_finite() or self.value < 0):
            raise ValueError("Expected finite non-negative interval energy")


def merge(previous: Reading, incoming: Reading) -> Reading:
    """Keep the best known value. A confirmed zero can correct a positive estimate."""
    if previous.value is None:
        return incoming
    if incoming.value is None:
        return previous
    confirmed = (Quality.MEASURED, Quality.CORRECTED)
    if previous.quality in confirmed:
        if incoming.quality not in confirmed or incoming.value == previous.value:
            return previous
        return Reading(incoming.value, Quality.CORRECTED)
    if previous.quality == Quality.ESTIMATED and incoming.quality == Quality.UNKNOWN:
        return previous
    return incoming
