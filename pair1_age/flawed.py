
from datetime import date

def calculate_age(dob, today=None):
    if today is None:
        today = date.today()

    return (today - dob).days // 365


if __name__ == "__main__":
    dob = date(2000, 12, 15)
    today = date(2026, 12, 2)

    print("Date of Birth:", dob)
    print("Current Date:", today)
    print("Calculated Age:", calculate_age(dob, today))
