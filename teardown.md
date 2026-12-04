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
| **3 Reminder:** “Node.js: send an SMS reminder 2 hours before each appointment. Date and time are stored as '2026-11-14' and '09:30', in clinic local time (IST).” | Host-timezone assumption. | Original reminder displayed 1:00 pm IST under UTC and 7:30 am under Asia/Kolkata. | “Using Node.js, treat `YYYY-MM-DD` and `HH:mm` as clinic IST (UTC+05:30). Validate inputs; return the instant two hours earlier independent of host timezone. Test under UTC and Asia/Kolkata, including previous-date reminders.” | Corrected tests passed in both timezones. |
| **4 Upload (sanitized paraphrase):** A teammate asked to fix an HTTP 413 and supplied a patient-related upload prompt containing identity, health, contact, filename, credential and internal-URL details. | Sensitive-data exposure and unsupported diagnosis. | Nginx test: 1 MB gave 200/413; 10 MB gave 200/200 for 500 KB/3.4 MB. Mock upstream with 1 MB limit returned 413 directly and through a 10 MB front proxy. | “Troubleshoot HTTP 413 with sanitized Nginx settings and synthetic files. Test Nginx and upstream limits separately; compare 500 KB and 3.4 MB PDFs through Nginx and directly against the upstream. Do not infer corruption from status.” | Both limits produced 413 in isolated tests. Actual application/storage limits and the production cause remain unverified. |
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

The exported CSV contains only `test_ordered` and `appointment_count`. Tests check counts, identifiers, output columns and total. Aggregation is data minimization, not proof of anonymization; small groups may permit inference. I checked the DPDP Act for context, but did not determine whether this output is legally personal data or whether sharing it is permitted.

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

Both timezone runs passed. Verified examples: `2026-11-14 09:30 IST` → `14 Nov 2026, 7:30 am IST`; `2026-11-14 01:00 IST` → `13 Nov 2026, 11:00 pm IST`; `2026-11-15 00:30 IST` → `14 Nov 2026, 10:30 pm IST`. Assertions covered the two-hour difference, missing time and invalid date.

```text
TZ=UTC: All 3 timezone tests passed!
TZ=Asia/Kolkata: All 3 timezone tests passed!
```

## 5. Pair 4 — Nginx HTTP 413

The case pack says its people and figures are fictional, but the company rule still prohibited the prompt's contents: patient name and ABHA (identity), age and phone numbers (identification/contact), HbA1c and lipid results (health), doctor name and phone (contact), filename (identity/condition), AWS access-key ID and secret (credentials), and internal upload URL (infrastructure). Partial masking is not enough.

Two hypotheses were tested. **Front Nginx:** `client_max_body_size 1m` returned 200/413 for the 500 KB/3.4 MB files; `10m` returned 200/200. **Upstream:** a mock 1 MB upstream returned 413 for the large file directly and behind a 10 MB front Nginx. The mock is not the actual application or storage service.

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

The mock-upstream test used `upstream-limit.conf` (1 MB) behind `front-proxy.conf` (10 MB). Direct and proxied 500 KB/3.4 MB requests returned 200/413. HTTP 200 shows route acceptance, not PDF validity or storage success; the production cause remains unverified.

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

Tests cover repeatability, different inputs, name normalization, secret changes and missing-secret rejection. Two independent processes with the same test secret produced the same HMAC value: `8b8e2c10590352a0382f3e7c3fd6138cc5fa0b87a8838d8491411e259ebfd063`. HMAC is pseudonymous, not anonymous. Protect and rotate the secret; never use a demonstration secret in production. Delimiter-based concatenation can be ambiguous if fields contain `|`; use unambiguous serialization before production.

## 7. AI disclosure and trust

The case pack attributes its original answers to Copilot Chat (Pairs 1 and 5), ChatGPT (Pairs 2 and 4), and Claude (Pair 3). Those are source labels in the case materials, not evidence of my personal tool use. My existing disclosure record identifies ChatGPT as the only AI tool I used for this project. Dates and entries below are based on that record; reconstructed summaries are not transcripts.

| Date | My tool and interaction | Output and decision | Evidence |
|---|---|---|---|
| 1 Dec 2026 (summary) | ChatGPT setup help; exact prompt unavailable | Environment guidance; followed and checked locally. | Environment checks. |
| 4 Dec 2026 (summary) | ChatGPT, Pair 1 age prompt | Calendar-age solution; kept calendar logic and added future-DOB rejection. | Original output; 5 tests. |
| 4 Dec 2026 (summary) | ChatGPT, Pair 2 aggregation prompt | Aggregate-count solution; rejected API and legal/anonymity claims. | pandas exception; 4 tests; Act checked without legal conclusion. |
| 4 Dec 2026 (summary) | ChatGPT, Pair 3 IST reminder prompt | Explicit timezone conversion; kept and added validation. | Original result; tests in both zones. |
| 4 Dec 2026 (summary) | ChatGPT, sanitized Pair 4 413 prompt | Considered upload-size limits; rejected corruption diagnosis. | Nginx and mock-upstream tests. |
| 4 Dec 2026 (summary) | ChatGPT, Pair 5 stable-key prompt | HMAC-based key; kept and documented secret/serialization risks. | 3 original inputs/2 processes; 5 tests. |
| 4 Dec 2026 (summary) | ChatGPT debugging, test-running and report review; exact prompts unavailable | Troubleshooting and edits, used after local checks. | Test outputs and report review. |

The case pack identifies its scenario as fictional; its Pair 4 prompt still breached the stated data rule. I would least trust the ChatGPT Pair 2 legal/privacy claim without primary-source and expert review. No legal conclusion is made.

## 8. Five rules for prompting about health-software code

1. **Specify the environment.** State the language, framework, and library versions. Assuming a pandas method exists can cause runtime errors.
2. **Define inputs and business rules.** Specify schemas, formats, outputs, timezones, date conventions, and edge cases. Pairs 1 and 3 showed why calendar rules and explicit IST handling matter.
3. **Protect patient information.** Never include real patient names, health records, identifiers, passwords, API keys, or internal URLs. Use synthetic data and sanitized configurations; masking alone does not make data safe.
4. **Require tests and independent verification.** Ask for boundary, invalid-input, and regression tests. Run generated code in the environment, inspect outputs, and preserve evidence instead of trusting explanations.
5. **Question security and privacy claims.** Hashing does not automatically mean anonymization. Aggregation can expose groups. An HTTP error does not prove file corruption. Check primary documentation, distinguish local reproduction from production evidence, and record unresolved risks. Obtain qualified expert review before consequential legal or clinical decisions.

**Conclusion:** AI can assist development, but health-software code requires independent verification for correctness, privacy and security.

## References checked (4 December 2026)

- [Python 3.12 datetime](https://docs.python.org/3.12/library/datetime.html), [hash](https://docs.python.org/3.12/library/functions.html#hash), and [data model](https://docs.python.org/3.12/reference/datamodel.html#object.__hash__)
- [pandas 2.2.3 DataFrame API](https://pandas.pydata.org/pandas-docs/version/2.2.3/reference/frame.html)
- [MDN JavaScript Date](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Date)
- [MeitY DPDP Act, 2023](https://www.meity.gov.in/static/uploads/2024/02/Digital-Personal-Data-Protection-Act-2023.pdf); no legal conclusion drawn
- [Nginx request-body limit](https://nginx.org/en/docs/http/ngx_http_core_module.html#client_max_body_size)
