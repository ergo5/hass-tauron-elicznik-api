from decimal import Decimal
from unittest import TestCase

from custom_components.tauron_elicznik_api.quality import Quality, Reading
from custom_components.tauron_elicznik_api.totals import confirmed_total


class TotalTests(TestCase):
    def test_summary_zero_requires_interval_evidence(self):
        zero = Reading(Decimal(0), Quality.MEASURED)
        self.assertIsNone(confirmed_total([], 24))
        self.assertIsNone(confirmed_total([zero] * 23, 24))
        for quality in (Quality.UNKNOWN, Quality.ESTIMATED):
            item = Reading(Decimal(0), quality)
            self.assertIsNone(confirmed_total([zero] * 23 + [item], 24))
        for hours in (23, 24, 25):
            self.assertEqual(confirmed_total([zero] * hours, hours), Decimal(0))
        corrected = Reading(Decimal("0.3"), Quality.CORRECTED)
        self.assertEqual(confirmed_total([zero, corrected], 2), Decimal("0.3"))
