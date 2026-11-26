import os
import unittest
from datetime import date

from sla.bizdays import business_days_between, load_holidays

HOLIDAYS = load_holidays(os.path.join(os.path.dirname(__file__), "..", "data", "holidays.txt"))


class BusinessDaysBetweenTest(unittest.TestCase):
    def test_empty_and_reversed_ranges(self):
        d = date(2026, 9, 14)
        self.assertEqual(business_days_between(d, d), 0)
        self.assertEqual(business_days_between(date(2026, 9, 18), d), 0)

    def test_half_open_within_a_week(self):
        # Mon..Fri exclusive of Fri = Mon-Thu
        self.assertEqual(business_days_between(date(2026, 9, 14), date(2026, 9, 18)), 4)
        self.assertEqual(business_days_between(date(2026, 9, 14), date(2026, 9, 15)), 1)

    def test_weekends_do_not_count(self):
        self.assertEqual(business_days_between(date(2026, 9, 18), date(2026, 9, 21)), 1)  # Fri -> Mon
        self.assertEqual(business_days_between(date(2026, 9, 19), date(2026, 9, 21)), 0)  # Sat -> Mon
        self.assertEqual(business_days_between(date(2026, 9, 14), date(2026, 9, 28)), 10)  # two full weeks

    def test_weekday_holiday_is_excluded(self):
        # Labor Day, Mon 2026-09-07
        self.assertEqual(business_days_between(date(2026, 9, 3), date(2026, 9, 9), HOLIDAYS), 3)

    def test_weekend_holiday_is_not_subtracted_twice(self):
        # Jul 3 (Fri, observed) and Jul 4 (Sat) are both listed; only Jul 3 is a lost business day.
        self.assertEqual(business_days_between(date(2026, 7, 2), date(2026, 7, 8), HOLIDAYS), 3)
        self.assertEqual(business_days_between(date(2026, 6, 29), date(2026, 7, 8), HOLIDAYS), 6)

    def test_duplicate_holidays_count_once(self):
        hol = [date(2026, 9, 7), date(2026, 9, 7)]
        self.assertEqual(business_days_between(date(2026, 9, 7), date(2026, 9, 9), hol), 1)

    def test_matches_day_by_day_count_for_a_year(self):
        start = date(2026, 1, 1)
        for offset in range(0, 366, 17):
            end = date.fromordinal(start.toordinal() + offset)
            expected = sum(1 for n in range(offset)
                           if date.fromordinal(start.toordinal() + n).weekday() < 5
                           and date.fromordinal(start.toordinal() + n) not in HOLIDAYS)
            self.assertEqual(business_days_between(start, end, HOLIDAYS), expected, end)


if __name__ == "__main__":
    unittest.main()
