"""Confirmed totals for one channel and zone."""
from decimal import Decimal
from typing import Optional

from .quality import Quality, Reading


def confirmed_total(intervals: list[Reading], expected_count: int) -> Optional[Decimal]:
    """Caller validates unique timestamps and derives count from the local calendar."""
    if expected_count <= 0 or len(intervals) != expected_count:
        return None
    total = Decimal(0)
    for reading in intervals:
        if reading.quality not in (Quality.MEASURED, Quality.CORRECTED):
            return None
        if reading.value is None:
            return None
        total += reading.value
    return total
