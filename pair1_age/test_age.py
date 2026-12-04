
import unittest
from datetime import date

from pair1_age.corrected import calculate_age


class TestCalculateAge(unittest.TestCase):

    def test_birthday_already_passed(self):
        self.assertEqual(
            calculate_age(date(2000, 5, 10), date(2026, 12, 2)),
            26
        )

    def test_birthday_not_yet_reached(self):
        self.assertEqual(
            calculate_age(date(2000, 12, 15), date(2026, 12, 2)),
            25
        )

    def test_birthday_today(self):
        self.assertEqual(
            calculate_age(date(2000, 12, 2), date(2026, 12, 2)),
            26
        )

    def test_leap_year_birthdate(self):
        self.assertEqual(
            calculate_age(date(2004, 2, 29), date(2025, 2, 28)),
            20
        )

    def test_future_date_of_birth_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "cannot be in the future"):
            calculate_age(date(2026, 12, 3), date(2026, 12, 2))


if __name__ == "__main__":
    unittest.main()
