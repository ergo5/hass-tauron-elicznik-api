"""Validate one meter and channel, using interval start times."""
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from typing import Iterable, Optional
from zoneinfo import ZoneInfo

from .quality import Reading
from .totals import confirmed_total

WARSAW = ZoneInfo("Europe/Warsaw")
UTC = timezone.utc
HOUR = timedelta(hours=1)


def confirmed_day(day: date, rows: Iterable[tuple[datetime, Reading]]) -> Optional[Decimal]:
    """Accept only a complete local day after revisions have been resolved."""
    start = datetime.combine(day, time.min, WARSAW).astimezone(UTC)
    end = datetime.combine(day + timedelta(days=1), time.min, WARSAW).astimezone(UTC)
    count = (end - start) // HOUR
    expected = {start + i * HOUR for i in range(count)}
    values = []
    for stamp, value in rows:
        if stamp.utcoffset() is None:
            return None
        instant = stamp.astimezone(UTC)
        if instant not in expected:
            return None
        expected.remove(instant)
        values.append(value)
    return confirmed_total(values, count)
