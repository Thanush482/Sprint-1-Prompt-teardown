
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


def create_safe_aggregate_report(input_file, minimum_group_size=5):
    if (
        not isinstance(minimum_group_size, int)
        or isinstance(minimum_group_size, bool)
        or minimum_group_size < 2
    ):
        raise ValueError("minimum_group_size must be an integer of at least 2")

    df = pd.read_csv(input_file)

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    if df["test_ordered"].isna().any():
        raise ValueError("test_ordered cannot contain null values")

    report = (
        df.groupby("test_ordered")
        .size()
        .reset_index(name="appointment_count")
    )

    # Suppress groups smaller than the configured threshold.
    report = report[
        report["appointment_count"] >= minimum_group_size
    ].reset_index(drop=True)

    return report


if __name__ == "__main__":
    result = create_safe_aggregate_report(
        "pair2_anonymization/appointments.csv",
        minimum_group_size=5,
    )

    print("Suppressed Aggregate Test Report:")
    print(result.to_string(index=False))

    output_file = "pair2_anonymization/aggregate_report.csv"
    result.to_csv(output_file, index=False)

    print(f"\nAggregate report saved successfully: {output_file}")
