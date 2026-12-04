from datetime import date

def age_years(dob: date, on: date) -> int:
    return (on - dob).days // 365

cases = [
    (date(2016, 11, 13), date(2026, 11, 12)),
    (date(2000, 12, 15), date(2026, 12, 2)),
    (date(2020, 2, 29), date(2021, 2, 28)),
]

for dob, on in cases:
    print(f"DOB={dob}, Date={on}, AI result={age_years(dob, on)}")
