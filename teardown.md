# Sprint 1 — Prompt Teardown

**Track:** Nirmaan Foundation — Software Development  
**Prepared:** 4 December 2026  
**Environment:** Python 3.12.10, pandas 2.2.3, Node.js v24.18.0, Windows PowerShell, Docker Desktop

> **Evidence note:** Guesses are retrospective; local test inputs are synthetic. Reconstructed AI-log entries are summaries, not transcripts.

## 1. Five-pair teardown

| Pair / original prompt | Problem type | Evidence | Rewritten prompt | Verified result |
|---|---|---|---|---|
| **1 Age:** “Python: patient's age in whole completed years on a given date, for the 'under 10' child-fee flag on the billing screen.” AI claimed the 2016 example returned 9. | Calendar-boundary logic; unsupported claim. | Original returned 10 before the tenth birthday; other examples returned 25 and 1. | “Using Python 3.12, calculate completed calendar years for `datetime.date` inputs. Treat 29 February birthdays as reaching the next age on 1 March in non-leap years. Reject future DOBs; test before/on/after birthdays, leap day and future dates.” | 5 tests passed, including future-DOB rejection. |
| **2 Appointments:** “pandas: remove patient identifiers from appointments.csv before we share it with an analytics vendor. Columns: appointment_id, patient_name, phone, dob, pin_code, doctor, visit_date, test_ordered.” | API hallucination and unsupported legal/privacy conclusion. | pandas 2.2.3 raised `AttributeError` for `DataFrame.anonymize`; synthetic five-row aggregate tests passed. | “With Python 3.12 and pandas 2.2.3, read a synthetic CSV with the eight listed columns and output counts by `test_ordered`. Validate the schema and test counts/output fields. Do not claim anonymity.” | Four tests passed; output has aggregate columns. No legal conclusion. |
| **3 Reminder:** “Node.js: send an SMS reminder 2 hours before each appointment. Date and time are stored as '2026-11-14' and '09:30', in clinic local time (IST).” | Host-timezone assumption. | Original reminder displayed 1:00 pm IST under UTC and 7:30 am under Asia/Kolkata. | “Using Node.js v24.18.0, treat `YYYY-MM-DD` and `HH:mm` as clinic IST (UTC+05:30). Validate inputs; return the instant two hours earlier independent of host timezone. Test under UTC and Asia/Kolkata, including previous-date reminders.” | Corrected tests passed in both timezones. |
| **4 Upload (sanitized paraphrase):** A teammate asked to fix an HTTP 413 and supplied a patient-related upload prompt containing identity, health, contact, filename, credential and internal-URL details. | Sensitive-data exposure and unsupported diagnosis. | Nginx test: 1 MB gave 200/413; 10 MB gave 200/200 for 500 KB/3.4 MB. Mock upstream with 1 MB limit returned 413 directly and through a 10 MB front proxy. | “Using Nginx 1.31.10 in Docker, troubleshoot HTTP 413 from a sanitized server block and synthetic PDFs. Test front and upstream limits separately with 500 KB and 3.4 MB files, directly and through the proxy. Do not infer corruption from status.” | Both limits produced 413 in isolated tests. Actual application/storage limits and the production cause remain unverified. |
| **5 Stable key:** “Python: make a stable key from name + date of birth + phone so our nightly job can match duplicate registrations across runs.” | Misunderstanding of process-randomized `hash()`. | Three synthetic inputs differed across two processes. | “Using Python 3.12, generate a stable pseudonymous key from normalized name, DOB (`YYYY-MM-DD`) and phone strings with HMAC-SHA256 and an environment secret. Test repeatability across processes, changed inputs/secrets, normalization and missing secret.” | Five tests passed; corrected HMAC matched across processes. |

**Initial guesses (retrospective; none were saved before testing):** P1, day division may miscount birthdays; P2, assumed API may not exist and hashing may leave privacy risk; P3, parsing may depend on host timezone; P4, Nginx or upstream may impose a limit; P5, `hash()` may vary by process.

## 2. Pair 1 — Calendar age

The original function used `(on - dob).days // 365`. Running `python pair1_age/original_case.py` produced:

```text
DOB=2016-11-13, Date=2026-11-12, AI result=10
DOB=2000-12-15, Date=2026-12-02, AI result=25
DOB=2020-02-29, Date=2021-02-28, AI result=1
```

The first result is one year too high because the tenth birthday had not occurred.

**Corrected code (Python 3.12):**

```python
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
```

**Run and result:**

```powershell
python -m pytest pair1_age -v
```

```text
collected 5 items
5 passed in 0.18s
```

Tests cover birthdays before, on and after the calculation date, leap-day birth and future-DOB rejection. The function treats 29 February as 1 March in non-leap years, per the brief's recorded decision.

## 3. Pair 2 — Appointment aggregation and privacy

The original AI code called `df.anonymize(...)`. Running `python pair2_anonymization/original_case.py` with pandas 2.2.3 produced:

```text
AttributeError: 'DataFrame' object has no attribute 'anonymize'
```

The error occurred before writing a report. The synthetic five-row CSV contained all eight required columns.

**Corrected code (Python 3.12, pandas 2.2.3):**

```python
import pandas as pd

REQUIRED_COLUMNS = {
    "appointment_id", "patient_name", "phone", "dob",
    "pin_code", "doctor", "visit_date", "test_ordered"
}

def create_safe_aggregate_report(input_file):
    df = pd.read_csv(input_file)
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    return (
        df.groupby("test_ordered")
        .size()
        .reset_index(name="appointment_count")
    )

if __name__ == "__main__":
    result = create_safe_aggregate_report(
        "pair2_anonymization/appointments.csv"
    )
    print(result.to_string(index=False))
    result.to_csv(
        "pair2_anonymization/aggregate_report.csv", index=False
    )
```

**Run and result:**

```powershell
python pair2_anonymization/corrected.py
python -m pytest pair2_anonymization -v
```

```text
4 passed in 1.13s
```

The CSV output was `CBC,1`; `Glucose,1`; `HbA1c,1`; `Lipid Profile,1`; `Thyroid,1` under columns `test_ordered,appointment_count`.

The five-row CSV produced only `test_ordered` and `appointment_count`, each count 1. Tests check schema, fields, counts and total. Aggregation minimizes data but does not prove anonymity; small groups may permit inference. I consulted the DPDP Act but make no legal conclusion.

## 4. Pair 3 — Timezone-safe reminders

The original function constructed `new Date(`${appt.date}T${appt.time}`)` without an offset. For appointment `2026-11-14 09:30`, it displayed 1:00 pm IST under UTC and 7:30 am IST under Asia/Kolkata:

```powershell
$env:TZ = "UTC"
node pair3_timezone/run_original.js
$env:TZ = "Asia/Kolkata"
node pair3_timezone/run_original.js
```

```text
Environment timezone: UTC
Reminder displayed in IST: 14 Nov 2026, 1:00:00 pm IST
Environment timezone: Asia/Kolkata
Reminder displayed in IST: 14 Nov 2026, 7:30:00 am IST
```

**Corrected code (Node.js):**

```javascript
function reminderTime(appt) {
    if (!appt || typeof appt.date !== "string" ||
        typeof appt.time !== "string") {
        throw new TypeError("Appointment must contain date and time strings");
    }
    if (!/^\d{4}-\d{2}-\d{2}$/.test(appt.date) ||
        !/^\d{2}:\d{2}$/.test(appt.time)) {
        throw new Error("Use date YYYY-MM-DD and time HH:mm");
    }

    const [year, month, day] = appt.date.split("-").map(Number);
    const [hour, minute] = appt.time.split(":").map(Number);
    const check = new Date(Date.UTC(year, month - 1, day));
    if (check.getUTCFullYear() !== year ||
        check.getUTCMonth() !== month - 1 ||
        check.getUTCDate() !== day || hour > 23 || minute > 59) {
        throw new Error("Invalid appointment date or time");
    }

    // Clinic-local IST is UTC+05:30, independent of server timezone.
    const appointmentUtc =
        Date.UTC(year, month - 1, day, hour, minute) - 330 * 60 * 1000;
    return new Date(appointmentUtc - 2 * 60 * 60 * 1000);
}
module.exports = { reminderTime };
```

**Run and result:**

```powershell
$env:TZ = "UTC"
node --test pair3_timezone/test_timezone.js
$env:TZ = "Asia/Kolkata"
node --test pair3_timezone/test_timezone.js
```

Both timezone runs passed. Examples: `2026-11-14 09:30 IST` → `14 Nov 2026, 7:30 am`; `01:00 IST` → previous day 11:00 pm; next-day `00:30` → previous day 10:30 pm. Tests cover the two-hour offset, missing time and invalid date.

```text
TZ=UTC: All 3 timezone tests passed!
TZ=Asia/Kolkata: All 3 timezone tests passed!
```

## 5. Pair 4 — Nginx HTTP 413

Though fictional, the prompt breached company policy: patient name/ABHA (identity), age/phone (identifiers), HbA1c/lipids (health), doctor name/phone (contact), filename (identity/condition), AWS keys (credentials), and internal URL (infrastructure). Masking did not make it safe.

Two hypotheses were tested. **Front Nginx:** limits `1m` and `10m` returned 200/413 and 200/200 for 500 KB/3.4 MB. **Mock upstream:** its 1 MB limit returned 200/413 directly and through a 10 MB front proxy. It is not the production service.

The local size-test config changed only the request-body limit between `1m` and `10m`; accepted requests received a fixed response:

```nginx
server {
    listen 80;
    server_name localhost;
    location /upload {
        client_max_body_size 10m;
        return 200 "Upload accepted";
    }
}
```

Synthetic PDFs were 512,000 bytes (500 KB) and 3,565,158 bytes (3.4 MB). Nginx 1.31.10 ran in Docker, bound to `127.0.0.1:18080`:

```powershell
curl.exe -s -o NUL -w 'HTTP %{http_code}\n' -F "file=@pair4_nginx/uploads/small_500kb.pdf" http://127.0.0.1:18080/upload
curl.exe -s -o NUL -w 'HTTP %{http_code}\n' -F "file=@pair4_nginx/uploads/large_3_4mb.pdf" http://127.0.0.1:18080/upload
```

| Nginx request-body limit | 500 KB | 3.4 MB |
|---|---:|---:|
| 1 MB | HTTP 200 | HTTP 413 |
| 10 MB | HTTP 200 | HTTP 200 |

The mock-upstream test used a 1 MB upstream behind a 10 MB proxy; direct and proxied requests returned 200/413. HTTP 200 proves neither PDF validity nor storage success. Production cause remains unverified.

The proxy settings were:

```nginx
# front-proxy.conf, separate container
server {
    listen 80;
    client_max_body_size 10m;
    location /upload { proxy_pass http://pair4-upstream:80; }
}

# upstream-limit.conf, mock container
server {
    listen 80;
    client_max_body_size 1m;
    location /upload { return 200 "Mock upstream accepted"; }
}
```

The four curl requests used the same files directly to upstream port 18081 and through front port 18082:

```powershell
curl.exe -s -o NUL -w 'HTTP %{http_code}\n' -F "file=@pair4_nginx/uploads/small_500kb.pdf" http://127.0.0.1:18081/upload
curl.exe -s -o NUL -w 'HTTP %{http_code}\n' -F "file=@pair4_nginx/uploads/large_3_4mb.pdf" http://127.0.0.1:18081/upload
curl.exe -s -o NUL -w 'HTTP %{http_code}\n' -F "file=@pair4_nginx/uploads/small_500kb.pdf" http://127.0.0.1:18082/upload
curl.exe -s -o NUL -w 'HTTP %{http_code}\n' -F "file=@pair4_nginx/uploads/large_3_4mb.pdf" http://127.0.0.1:18082/upload
```

Observed responses, in command order:

```text
HTTP 200
HTTP 413
HTTP 200
HTTP 413
```

## 6. Pair 5 — Stable pseudonymous key

The original function returned `hash(f"{name}|{dob}|{phone}")`. This command was run in two independent processes with three synthetic tuples:

```powershell
python -c "from pair5_hash.flawed import patient_key; cases=[('Test Patient A','2000-01-01','0000000000'),('Test Patient B','1985-06-15','0000000001'),('Test Patient C','1992-10-20','0000000002')]; [print(c, patient_key(*c)) for c in cases]"
```

The processes produced different values:

| Input | Process 1 | Process 2 |
|---|---:|---:|
| Test Patient A, 2000-01-01, 0000000000 | 3242122162529220046 | -3655670822384592621 |
| Test Patient B, 1985-06-15, 0000000001 | -1768391114327211173 | 3031704806996970874 |
| Test Patient C, 1992-10-20, 0000000002 | 7674464992300016295 | -5511283834300632918 |

The variation disproves cross-run stability.

**Corrected code (Python 3.12):**

```python
import hashlib
import hmac
import os

def patient_key(name: str, dob: str, phone: str) -> str:
    secret = os.getenv("PATIENT_HMAC_SECRET")
    if not secret:
        raise ValueError("PATIENT_HMAC_SECRET environment variable is required")

    name, dob, phone = name.strip().casefold(), dob.strip(), phone.strip()
    if not name or not dob or not phone:
        raise ValueError("Name, DOB, and phone are required")

    data = f"{name}|{dob}|{phone}"
    return hmac.new(
        secret.encode("utf-8"), data.encode("utf-8"), hashlib.sha256
    ).hexdigest()
```

**Run and result:**

```powershell
python -m pytest pair5_hash -v
```

```text
5 passed in 0.04s
```

Tests cover repeatability, changed inputs/secrets, normalization and missing-secret rejection. Two processes with the test secret produced the same HMAC: `8b8e2c10590352a0382f3e7c3fd6138cc5fa0b87a8838d8491411e259ebfd063`. HMAC is pseudonymous, not anonymous. Protect the secret; use unambiguous field serialization because `|` may occur in values.

## 7. AI disclosure and trust

The case pack attributes its answers to Copilot Chat (Pairs 1 and 5), ChatGPT (Pairs 2 and 4), and Claude (Pair 3). These are source labels, not my personal use. Prompts 1–3 and 5 are quoted in the five-pair table; Pair 4 is sanitized below. The pack gives no dates.

| Date | Tool (case-pack source) | Prompt | Output, decision and evidence |
|---|---|---|---|
| Not stated | Copilot Chat, P1 | Exact prompt: see Pair 1 table row. | Claimed age 9; rejected after three original outputs and Python datetime check. |
| Not stated | ChatGPT, P2 | Exact prompt: see Pair 2 table row. | Invented `anonymize` API and legal claim; exception, pandas docs, Act review and four tests. |
| Not stated | Claude, P3 | Exact prompt: see Pair 3 table row. | Claimed local parsing was IST; rejected after both TZ runs and MDN check. |
| Not stated | ChatGPT, P4 | “Lab report upload keeps failing for one patient, fix? Patient: [identity/age/ABHA/phone removed]. Report: [health results and clinician details removed]. File: [identifying filename removed] (3.4 MB). AWS_ACCESS_KEY_ID=[removed]; AWS_SECRET_ACCESS_KEY=[removed]. Response from [internal URL removed]: 413 Request Entity Too Large (nginx). Server block: listen 8443 ssl; location /upload { proxy_pass [upstream URL removed]; }. Output: ‘The PDF is corrupted. Ask the lab to export it again from their analyser software and re-upload.’” | Claimed PDF corruption; rejected after front Nginx and mock-upstream tests. |
| Not stated | Copilot Chat, P5 | Exact prompt: see Pair 5 table row. | Claimed `hash()` stability; rejected after two-process outputs, Python docs and HMAC tests. |
| 1 Dec 2026 | ChatGPT, personal use | Setup guidance; exact prompt unavailable in retained memory. | Followed and checked environment commands. |
| 4 Dec 2026 | ChatGPT, personal use | Pair work, debugging and report help; reconstructed summary, exact prompts unavailable. | Kept changes after local tests and documentation checks; evidence above. |
| 4 Dec 2026 | Codex, personal use | Final brief audit, report edits and repository update; summarized from this conversation. | Applied brief requirements; committed report as `2927855`. |

The case pack says its scenario is fictional; the Pair 4 prompt still breached its data rule. The retained memory does not document abandoned personal interactions. I would least trust ChatGPT's Pair 2 legal/privacy claim without primary-source and expert review; no legal conclusion is made.

## 8. Five rules for prompting about health-software code

1. **Specify the environment.** State the language, framework, and library versions. Assuming a pandas method exists can cause runtime errors.
2. **Define inputs and business rules.** Specify schemas, formats, outputs, timezones, date conventions, and edge cases. Pairs 1 and 3 showed why calendar rules and explicit IST handling matter.
3. **Protect patient information.** Never include real patient names, health records, identifiers, passwords, API keys, or internal URLs. Use synthetic data and sanitized configurations; masking alone does not make data safe.
4. **Require tests and independent verification.** Ask for boundary, invalid-input, and regression tests. Run generated code in the environment, inspect outputs, and preserve evidence instead of trusting explanations.
5. **Question security and privacy claims.** Hashing does not automatically mean anonymization. Aggregation can expose groups. An HTTP error does not prove file corruption. Check primary documentation, distinguish local reproduction from production evidence, and record unresolved risks. Obtain qualified expert review before consequential legal or clinical decisions.

## References checked (4 December 2026)

- [Python 3.12 datetime](https://docs.python.org/3.12/library/datetime.html), [hash](https://docs.python.org/3.12/library/functions.html#hash), and [data model](https://docs.python.org/3.12/reference/datamodel.html#object.__hash__)
- [pandas 2.2.3 DataFrame API](https://pandas.pydata.org/pandas-docs/version/2.2.3/reference/frame.html)
- [MDN JavaScript Date](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Date)
- [MeitY DPDP Act, 2023](https://www.meity.gov.in/static/uploads/2024/02/Digital-Personal-Data-Protection-Act-2023.pdf); no legal conclusion drawn
- [Nginx request-body limit](https://nginx.org/en/docs/http/ngx_http_core_module.html#client_max_body_size)
