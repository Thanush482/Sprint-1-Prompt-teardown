
import hashlib
import hmac
import os


def patient_key(name: str, dob: str, phone: str) -> str:
    secret = os.getenv("PATIENT_HMAC_SECRET")

    if not secret:
        raise ValueError("PATIENT_HMAC_SECRET environment variable is required")

    name = name.strip().casefold()
    dob = dob.strip()
    phone = phone.strip()

    if not name or not dob or not phone:
        raise ValueError("Name, DOB, and phone are required")

    patient_data = f"{name}|{dob}|{phone}"

    return hmac.new(
        secret.encode("utf-8"),
        patient_data.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()
