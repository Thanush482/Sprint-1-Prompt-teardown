
import pytest
from pair5_hash.corrected import patient_key


def test_same_input_produces_same_key(monkeypatch):
    monkeypatch.setenv("PATIENT_HMAC_SECRET", "test-secret")
    first = patient_key("Aarav Mehta", "1990-04-12", "9000000001")
    second = patient_key("Aarav Mehta", "1990-04-12", "9000000001")
    assert first == second


def test_different_inputs_produce_different_keys(monkeypatch):
    monkeypatch.setenv("PATIENT_HMAC_SECRET", "test-secret")
    first = patient_key("Aarav Mehta", "1990-04-12", "9000000001")
    second = patient_key("Diya Shah", "1985-08-23", "9000000002")
    assert first != second


def test_name_normalization(monkeypatch):
    monkeypatch.setenv("PATIENT_HMAC_SECRET", "test-secret")
    first = patient_key("Aarav Mehta", "1990-04-12", "9000000001")
    second = patient_key("  AARAV MEHTA  ", "1990-04-12", "9000000001")
    assert first == second


def test_different_secret_produces_different_key(monkeypatch):
    monkeypatch.setenv("PATIENT_HMAC_SECRET", "secret-one")
    first = patient_key("Aarav Mehta", "1990-04-12", "9000000001")

    monkeypatch.setenv("PATIENT_HMAC_SECRET", "secret-two")
    second = patient_key("Aarav Mehta", "1990-04-12", "9000000001")
    assert first != second


def test_missing_secret_is_rejected(monkeypatch):
    monkeypatch.delenv("PATIENT_HMAC_SECRET", raising=False)
    with pytest.raises(ValueError, match="PATIENT_HMAC_SECRET"):
        patient_key("Aarav Mehta", "1990-04-12", "9000000001")
