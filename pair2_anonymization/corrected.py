import pandas as pd

REQUIRED_COLUMNS = {
    "appointment_id",
    "patient_name",
    "phone",
    "dob",
    "pin_code",
    "doctor",
    "visit_date",
    "test_ordered",
}

def create_safe_aggregate_report(input_file):
    df = pd.read_csv(input_file)

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    # Export aggregate counts, not individual patient records.
    report = (
        df.groupby("test_ordered")
        .size()
        .reset_index(name="appointment_count")
    )

    return report


if __name__ == "__main__":
    result = create_safe_aggregate_report(
        "pair2_anonymization/appointments.csv"
    )

    print("Aggregated Test Report:")
    print(result.to_string(index=False))

    output_file = "pair2_anonymization/aggregate_report.csv"
    result.to_csv(output_file, index=False)

    print(f"\nAggregate report saved successfully: {output_file}")
