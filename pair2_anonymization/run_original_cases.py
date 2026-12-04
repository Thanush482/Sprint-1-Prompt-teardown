"""Reproduce the original pandas API failure on three synthetic input sizes."""

from pathlib import Path
import tempfile

import pandas as pd

from corrected import create_safe_aggregate_report


ROOT = Path(__file__).resolve().parents[1]
COLUMNS = [
    "appointment_id",
    "patient_name",
    "phone",
    "dob",
    "pin_code",
    "doctor",
    "visit_date",
    "test_ordered",
]

single = pd.DataFrame(
    [["S1", "Synthetic A", "0000000001", "2000-01-01", "000001", "Dr Synthetic", "2026-01-01", "CBC"]],
    columns=COLUMNS,
)
five = pd.read_csv(ROOT / "pair2_anonymization" / "appointments.csv")
empty = pd.DataFrame(columns=COLUMNS)

for label, frame in (
    ("one-row synthetic CSV", single),
    ("five-row case-pack CSV", five),
    ("empty schema-only CSV", empty),
):
    print(f"CASE: {label}; input rows={len(frame)}")
    try:
        # This is the call used in the original generated answer.
        frame.anonymize(columns=["patient_name", "phone"], method="sha256")
    except Exception as exc:
        print(f"Original claimed call: {type(exc).__name__}: {exc}")

    with tempfile.TemporaryDirectory() as temp_dir:
        csv_path = Path(temp_dir) / "synthetic.csv"
        frame.to_csv(csv_path, index=False)
        report = create_safe_aggregate_report(csv_path)
    if report.empty:
        print("Corrected aggregate: empty; columns=test_ordered,appointment_count")
    else:
        print("Corrected aggregate:")
        print(report.to_string(index=False))
