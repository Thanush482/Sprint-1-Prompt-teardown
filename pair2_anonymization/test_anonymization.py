import unittest
from pathlib import Path

from pair2_anonymization.corrected import create_safe_aggregate_report


class TestAppointmentAggregation(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        csv_path = Path(__file__).with_name("appointments.csv")
        cls.report = create_safe_aggregate_report(csv_path)

    def test_expected_test_counts(self):
        counts = dict(zip(
            self.report["test_ordered"],
            self.report["appointment_count"]
        ))

        expected = {
            "CBC": 1,
            "Glucose": 1,
            "HbA1c": 1,
            "Lipid Profile": 1,
            "Thyroid": 1,
        }

        self.assertEqual(counts, expected)

    def test_personal_identifiers_not_exported(self):
        forbidden_columns = {
            "appointment_id", "patient_name", "phone",
            "dob", "pin_code", "doctor", "visit_date"
        }

        self.assertTrue(
            forbidden_columns.isdisjoint(self.report.columns)
        )

    def test_report_contains_only_aggregate_columns(self):
        self.assertEqual(
            list(self.report.columns),
            ["test_ordered", "appointment_count"]
        )

    def test_total_appointment_count_is_preserved(self):
        self.assertEqual(
            self.report["appointment_count"].sum(),
            5
        )


if __name__ == "__main__":
    unittest.main()
