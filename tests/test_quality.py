import unittest
from decimal import Decimal

from custom_components.tauron_elicznik_api.quality import Quality, Reading, merge


class QualityTests(unittest.TestCase):
    def setUp(self):
        self.actual = Reading(Decimal("1.2"), Quality.MEASURED)
        self.zero = Reading(Decimal("0"), Quality.MEASURED)
        self.estimate = Reading(Decimal("3"), Quality.ESTIMATED)
        self.gap = Reading(None, Quality.MISSING)

    def test_zero_is_data(self):
        self.assertEqual(merge(self.gap, self.zero), self.zero)
        self.assertEqual(merge(self.estimate, self.zero), self.zero)

    def test_outage_and_estimate_preserve_confirmed_readings(self):
        for old in (self.actual, self.zero, merge(self.actual, self.zero)):
            for new in (self.gap, Reading(None, Quality.INVALID), self.estimate,
                        Reading(Decimal("2"), Quality.UNKNOWN)):
                with self.subTest(old=old, new=new):
                    self.assertEqual(merge(old, new), old)

    def test_repair_and_replay(self):
        old = merge(self.gap, self.estimate)
        self.assertEqual(merge(old, self.actual), self.actual)
        fixed = merge(self.actual, self.zero)
        self.assertEqual(fixed, Reading(Decimal("0"), Quality.CORRECTED))
        self.assertEqual(merge(fixed, self.zero), fixed)

    def test_invalid_input(self):
        for value in (None, Decimal("-1"), Decimal("NaN"), Decimal("Infinity")):
            with self.assertRaises(ValueError):
                Reading(value, Quality.MEASURED)
        with self.assertRaises(ValueError):
            Reading(Decimal("0"), Quality.MISSING)
