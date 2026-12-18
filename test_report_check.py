import unittest
from datetime import date
from report_check import validate

DAY = date(2026, 12, 18)


def check(rows, **overrides):
    payload = dict(day=DAY.isoformat(), status="complete", expected_count=len(rows), orders=rows)
    return validate({**payload, **overrides}, DAY)


class TestReport(unittest.TestCase):
    def test_zero(self):
        self.assertEqual(check([])["gross_usd"], "0.00")

    def test_cents(self):
        self.assertEqual(check([dict(id="a", usd_cents=10), dict(id="b", usd_cents=20)])["gross_usd"], "0.30")

    def test_failed_sync(self):
        with self.assertRaises(ValueError):
            check([], status="error")

    def test_stale(self):
        with self.assertRaises(ValueError):
            check([], day="2026-12-17")

    def test_missing_page(self):
        with self.assertRaises(ValueError):
            check([], expected_count=12)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            check([dict(id="a", usd_cents=1)] * 2)

    def test_bad_amounts(self):
        for value in [0.1, -5, None, "12", True]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                check([dict(id="a", usd_cents=value)])

    def test_blank_id(self):
        with self.assertRaises(ValueError):
            check([dict(id=" ", usd_cents=20)])

    def test_invalid_count(self):
        with self.assertRaises(ValueError):
            check([], expected_count=False)
