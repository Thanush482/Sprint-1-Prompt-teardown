def patient_key(name: str, dob: str, phone: str) -> int:
    return hash(f"{name}|{dob}|{phone}")
