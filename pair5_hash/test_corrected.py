
import pytest
from pair5_hash.corrected import patient_key


VALID_SECRET = "test-secret-for-patient-hmac-32-bytes"


def test_same_input_produces_same_key(monkeypatch):
    monkeypatch.setenv("PATIENT_HMAC_SECRET", VALID_SECRET)

    first = patient_key("Aarav Mehta", "1990-04-12", "9000000001")
    second = patient_key("Aarav Mehta", "1990-04-12", "9000000001")

    assert first == second


def test_different_inputs_produce_different_keys(monkeypatch):
    monkeypatch.setenv("PATIENT_HMAC_SECRET", VALID_SECRET)

    first = patient_key("Aarav Mehta", "1990-04-12", "9000000001")
    second = patient_key("Diya Shah", "1985-08-23", "9000000002")

    assert first != second


def test_name_normalization(monkeypatch):
    monkeypatch.setenv("PATIENT_HMAC_SECRET", VALID_SECRET)

    first = patient_key("Aarav Mehta", "1990-04-12", "9000000001")
    second = patient_key("  AARAV MEHTA  ", "1990-04-12", "9000000001")

    assert first == second


def test_different_secret_produces_different_key(monkeypatch):
    monkeypatch.setenv("PATIENT_HMAC_SECRET", VALID_SECRET)
    first = patient_key("Aarav Mehta", "1990-04-12", "9000000001")

    monkeypatch.setenv("PATIENT_HMAC_SECRET", "another-test-secret-for-hmac-32bytes")
    second = patient_key("Aarav Mehta", "1990-04-12", "9000000001")

    assert first != second


def test_missing_secret_is_rejected(monkeypatch):
    monkeypatch.delenv("PATIENT_HMAC_SECRET", raising=False)

    with pytest.raises(ValueError, match="PATIENT_HMAC_SECRET"):
        patient_key("Aarav Mehta", "1990-04-12", "9000000001")


def test_weak_secret_is_rejected(monkeypatch):
    monkeypatch.setenv("PATIENT_HMAC_SECRET", "short-secret")

    with pytest.raises(ValueError, match="at least 32 bytes"):
        patient_key("Aarav Mehta", "1990-04-12", "9000000001")


@pytest.mark.parametrize("dob", ["1990/04/12", "12-04-1990", "not-a-date"])
def test_invalid_dob_format_is_rejected(monkeypatch, dob):
    monkeypatch.setenv("PATIENT_HMAC_SECRET", VALID_SECRET)

    with pytest.raises(ValueError):
        patient_key("Aarav Mehta", dob, "9000000001")


def test_invalid_calendar_date_is_rejected(monkeypatch):
    monkeypatch.setenv("PATIENT_HMAC_SECRET", VALID_SECRET)

    with pytest.raises(ValueError, match="valid calendar date"):
        patient_key("Aarav Mehta", "1990-02-30", "9000000001")


@pytest.mark.parametrize(
    "name,dob,phone",
    [
        ("", "1990-04-12", "9000000001"),
        ("Aarav Mehta", "1990-04-12", ""),
    ],
)
def test_empty_values_are_rejected(monkeypatch, name, dob, phone):
    monkeypatch.setenv("PATIENT_HMAC_SECRET", VALID_SECRET)

    with pytest.raises(ValueError):
        patient_key(name, dob, phone)


def test_non_string_input_is_rejected(monkeypatch):
    monkeypatch.setenv("PATIENT_HMAC_SECRET", VALID_SECRET)

    with pytest.raises(TypeError):
        patient_key(None, "1990-04-12", "9000000001")
