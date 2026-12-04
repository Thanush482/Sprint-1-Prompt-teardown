
from datetime import date

def calculate_age(dob, today=None):
    if today is None:
        today = date.today()

    if dob > today:
        raise ValueError("Date of birth cannot be in the future")

    age = today.year - dob.year

    if (today.month, today.day) < (dob.month, dob.day):
        age -= 1

    return age


if __name__ == "__main__":
    dob = date(2000, 12, 15)
    today = date(2026, 12, 2)

    print("Date of Birth:", dob)
    print("Current Date:", today)
    print("Corrected Age:", calculate_age(dob, today))
