
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from pair2_anonymization.corrected import create_safe_aggregate_report


class TestAppointmentAggregation(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.csv_path = Path(__file__).with_name("appointments.csv")
        cls.report = create_safe_aggregate_report(
            cls.csv_path,
            minimum_group_size=2,
        )

    def test_groups_below_threshold_are_suppressed(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            csv_path = Path(temp_dir) / "appointments.csv"
            data = pd.DataFrame({
                "appointment_id": ["A1", "A2", "A3"],
                "patient_name": ["Synthetic A", "Synthetic B", "Synthetic C"],
                "phone": ["0000000001", "0000000002", "0000000003"],
                "dob": ["2000-01-01", "2000-01-02", "2000-01-03"],
                "pin_code": ["000001", "000002", "000003"],
                "doctor": ["Dr Synthetic"] * 3,
                "visit_date": ["2026-01-01", "2026-01-02", "2026-01-03"],
                "test_ordered": ["CBC", "HbA1c", "HbA1c"],
            })
            data.to_csv(csv_path, index=False)

            report = create_safe_aggregate_report(
                csv_path,
                minimum_group_size=2,
            )

            self.assertEqual(
                report.to_dict("records"),
                [{"test_ordered": "HbA1c", "appointment_count": 2}],
            )

    def test_groups_at_threshold_are_retained(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            csv_path = Path(temp_dir) / "appointments.csv"

            data = pd.DataFrame({
                "appointment_id": ["A1", "A2"],
                "patient_name": ["Synthetic A", "Synthetic B"],
                "phone": ["0000000001", "0000000002"],
                "dob": ["2000-01-01", "2000-01-02"],
                "pin_code": ["000001", "000002"],
                "doctor": ["Dr Synthetic", "Dr Synthetic"],
                "visit_date": ["2026-01-01", "2026-01-02"],
                "test_ordered": ["CBC", "CBC"],
            })
            data.to_csv(csv_path, index=False)

            report = create_safe_aggregate_report(
                csv_path,
                minimum_group_size=2,
            )

            self.assertEqual(len(report), 1)
            self.assertEqual(report.iloc[0]["appointment_count"], 2)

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

    def test_total_retained_count_does_not_exceed_input(self):
        original = pd.read_csv(self.csv_path)
        self.assertLessEqual(
            self.report["appointment_count"].sum(),
            len(original),
        )

    def test_invalid_threshold_is_rejected(self):
        for threshold in (0, 1, -1, 2.5, True):
            with self.subTest(threshold=threshold):
                with self.assertRaises(ValueError):
                    create_safe_aggregate_report(
                        self.csv_path,
                        minimum_group_size=threshold,
                    )

    def test_null_test_category_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            csv_path = Path(temp_dir) / "appointments.csv"

            data = pd.DataFrame({
                "appointment_id": ["A1"],
                "patient_name": ["Synthetic A"],
                "phone": ["0000000001"],
                "dob": ["2000-01-01"],
                "pin_code": ["000001"],
                "doctor": ["Dr Synthetic"],
                "visit_date": ["2026-01-01"],
                "test_ordered": [None],
            })
            data.to_csv(csv_path, index=False)

            with self.assertRaises(ValueError):
                create_safe_aggregate_report(csv_path)


if __name__ == "__main__":
    unittest.main()
