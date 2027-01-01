"""Synthetic hourly profiles with independent UTC boundaries."""
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from unittest import TestCase
from zoneinfo import ZoneInfo

from custom_components.tauron_elicznik_api.day import confirmed_day
from custom_components.tauron_elicznik_api.quality import Quality, Reading


def profile(start, count):
    first = datetime.fromisoformat(start)
    return [((first + timedelta(hours=i)).astimezone(ZoneInfo("Europe/Warsaw")),
             Reading(Decimal("0.1"), Quality.MEASURED)) for i in range(count)]


class CalendarTests(TestCase):
    def test_spring_gap(self):
        rows = profile("2026-03-28T23:00:00+00:00", 23)
        self.assertEqual(confirmed_day(date(2026, 3, 29), reversed(rows)), Decimal("2.3"))

    def test_autumn_repeat(self):
        rows = profile("2026-10-24T22:00:00+00:00", 25)
        day = date(2026, 10, 25)
        self.assertEqual(confirmed_day(day, rows), Decimal("2.5"))
        rows[3] = rows[2]
        self.assertIsNone(confirmed_day(day, rows))

    def test_wrong_hour_with_correct_count(self):
        rows = profile("2026-12-27T23:00:00+00:00", 24)
        day = date(2026, 12, 28)
        self.assertEqual(confirmed_day(day, rows), Decimal("2.4"))
        stamp, reading = rows[0]
        for wrong in (stamp.replace(tzinfo=None), stamp + timedelta(minutes=15),
                      stamp + timedelta(days=1), rows[1][0].astimezone(timezone.utc)):
            self.assertIsNone(confirmed_day(day, [(wrong, reading)] + rows[1:]))
