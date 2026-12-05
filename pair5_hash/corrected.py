
import hashlib
import hmac
import json
import os
import re
from datetime import date


def patient_key(name: str, dob: str, phone: str) -> str:
    secret = os.environ.get("PATIENT_HMAC_SECRET")

    if not secret or len(secret.encode("utf-8")) < 32:
        raise ValueError("PATIENT_HMAC_SECRET must be at least 32 bytes")

    if not all(isinstance(v, str) for v in (name, dob, phone)):
        raise TypeError("Name, DOB and phone must be strings")

    name = name.strip().casefold()
    phone = phone.strip()

    if not name or not phone or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", dob):
        raise ValueError("Name, phone and DOB in YYYY-MM-DD format are required")

    try:
        dob = date.fromisoformat(dob).isoformat()
    except ValueError:
        raise ValueError("DOB is not a valid calendar date") from None

    payload = json.dumps(
        [name, dob, phone],
        ensure_ascii=False,
        separators=(",", ":")
    ).encode("utf-8")

    return hmac.new(
        secret.encode("utf-8"),
        payload,
        hashlib.sha256
    ).hexdigest()
