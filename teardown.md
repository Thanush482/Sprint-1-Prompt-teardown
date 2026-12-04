# Sprint 1 — Prompt Teardown

**Track:** Nirmaan Foundation — Software Development  
**Prepared:** 4 December 2026  
**Environment:** Python 3.12.10, pandas 2.2.3, Node.js v24.18.0, Windows PowerShell, Docker Desktop

> **Evidence note:** Guesses are retrospective; test data synthetic; AI logs reconstructed.

## 1. Five-pair teardown

| Pair / original prompt | Problem type | Evidence | Rewritten prompt | Verified result |
|---|---|---|---|---|
| **1 Age:** Python completed-age prompt; answer claimed 9 for a date one day before the tenth birthday. | Calendar boundary. | Original outputs: 10, 25, 1; first was wrong. | Rewritten prompt P1 below. | 5 corrected tests passed. |
| **2 Appointments:** Pandas “anonymize” prompt with eight identifier and appointment columns. | Nonexistent API; unsupported privacy claim. | `AttributeError` on 1, 5, and 0 rows; aggregation returned only counts. | Rewritten prompt P2 below. | 4 tests passed; outputs below. |
| **3 Reminder:** Send two hours before `2026-11-14 09:30` clinic IST. | Host-timezone assumption. | Original display: 1 pm IST under UTC; 7:30 am under Asia/Kolkata. | Rewritten prompt P3 below. | 3 tests passed under both zones. |
| **4 Upload:** Sanitized 413 prompt included identity, health, contact, credential, filename, and internal URL details. | Sensitive-data exposure; unsupported diagnosis. | 1 MB upstream returned 413 directly and via 10 MB front proxy. | Rewritten prompt P4 below. | Local hypotheses tested; production cause unknown. |
| **5 Stable key:** Python key from name, DOB, phone for nightly matching. | Process-randomized `hash()`. | Three synthetic keys differed across two processes. | Rewritten prompt P5 below. | 5 tests passed; HMAC consistent; pseudonymous only. |


### Rewritten prompts in full

**P1 — Age:** With Python 3.12, accept two `datetime.date` values: DOB and billing date. Return completed calendar years; treat 29 February birthdays as turning on 1 March in non-leap years; reject future DOB. Test before/on/after birthday, leap day, and future DOB.

**P2 — Appointment export:** With Python 3.12 and pandas 2.2.3, read the eight-column synthetic CSV and return counts by `test_ordered`. Validate required columns; test one, five, and zero rows, result schema, counts, and total. Do not call it anonymized or make a legal conclusion.

**P3 — Reminder:** With Node.js v24.18.0, accept `YYYY-MM-DD` and `HH:mm` as clinic IST (UTC+05:30); validate both; return the instant two hours earlier independent of server timezone. Test UTC and Asia/Kolkata, invalid input, and previous-date boundaries.

**P4 — Upload:** With Nginx 1.31.10 in Docker, diagnose 413 from a sanitized config using synthetic 500 KB and 3.4 MB PDFs. Test front and upstream limits separately, directly and through proxy. Include config, curl commands, and status codes. Do not infer corruption or production cause.

**P5 — Stable key:** With Python 3.12, make a pseudonymous HMAC-SHA256 key from normalized name, DOB string (`YYYY-MM-DD`), and phone string, using an environment secret. Test repeatability across processes, changed input/secret, normalization, and missing secret; never log the secret.

**First-read hypotheses (retrospective; no guesses were saved before testing):** P1: day division can miscount birthdays; P2: the pandas method may not exist and group counts may retain linkage risk; P3: parsing a date-time without an offset may depend on host timezone; P4: either proxy layer may impose the 413 limit; P5: Python's process hash may not persist across runs. These are reconstructed expectations, not contemporaneous evidence.

## 2. Pair 1 — Calendar age

The original function used `(on - dob).days // 365`. Running `python pair1_age/original_case.py` produced:

```text
DOB=2016-11-13, Date=2026-11-12, AI result=10
DOB=2000-12-15, Date=2026-12-02, AI result=25
DOB=2020-02-29, Date=2021-02-28, AI result=1
```

The first result is one year too high because the tenth birthday had not occurred. Python documents date subtraction as a `timedelta` day count, not completed age; comparing year/month/day is needed for birthday boundaries. The 29-February policy is a business rule from the brief, not a Python default.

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

The error occurred before writing a report. Here are the five made-up CSV rows used; all people and fields are synthetic:

```csv
appointment_id,patient_name,phone,dob,pin_code,doctor,visit_date,test_ordered
A001,Aarav Mehta,9000000001,1990-04-12,560001,Dr Rao,2026-11-20,HbA1c
A002,Diya Shah,9000000002,1985-08-23,400001,Dr Patel,2026-11-21,Lipid Profile
A003,Kabir Nair,9000000003,2001-01-15,682001,Dr Kumar,2026-11-22,CBC
A004,Anaya Das,9000000004,1978-06-30,110001,Dr Singh,2026-11-23,Glucose
A005,Ishaan Roy,9000000005,1995-12-05,700001,Dr Rao,2026-11-24,Thyroid
```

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
python pair2_anonymization/run_original_cases.py
python pair2_anonymization/corrected.py
python -m pytest pair2_anonymization -v
```

```text
one row: AttributeError: 'DataFrame' object has no attribute 'anonymize'; corrected output: CBC 1
five rows: same AttributeError; corrected counts: CBC 1, Glucose 1, HbA1c 1, Lipid Profile 1, Thyroid 1
zero rows: same AttributeError; corrected output: empty aggregate with columns test_ordered, appointment_count
4 corrected tests passed
```

The CSV output was `CBC,1`; `Glucose,1`; `HbA1c,1`; `Lipid Profile,1`; `Thyroid,1` under columns `test_ordered,appointment_count`.

The pandas 2.2.3 API has no `anonymize`; `groupby`/`size` aggregate but do not de-identify. DPDP Act §2(t) defines personal data through identifiability; it does not decide this vendor export's legality. Small groups may expose people; no anonymity claim is made.

## 4. Pair 3 — Timezone-safe reminders

The original function constructed the appointment from a date-time without an offset. MDN distinguishes ISO date-only strings (parsed as UTC) from date-times without offsets (interpreted in local time), explaining why the input shifts with the host timezone. For `2026-11-14 09:30`, it displayed 1 pm IST under UTC and 7:30 am under Asia/Kolkata:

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

Hypotheses: front-proxy limit or separate upstream limit; both were tested locally, not in production.

The local size-test block used fixed responses and changed only its request-body limit (`1m` or `10m`):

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

The mock 1 MB upstream rejected the large request directly and through the 10 MB proxy. HTTP 200 proves neither PDF validity nor storage; production cause is unknown.

Nginx documents `client_max_body_size` with a 1 MB default and says exceeding it returns 413. The tests support a size-limit explanation in the local setup, not a production diagnosis. NGINX CVE-2026-118899 is a distinct TLS 1.3 request-body infinite-loop denial of service; NGINX lists 1.31.9+ as fixed, and NVD records the CNA rating as CVSS-B 8.7 HIGH (NVD assessment N/A). Our 1.31.10 test used plain HTTP without TLS, so it did not reproduce that CVE and the 413 is expected limit behavior.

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

The original function returned `hash(f"{name}|{dob}|{phone}")`. The same command was run in two processes with three synthetic tuples:

```powershell
python -c "from pair5_hash.flawed import patient_key; cases=[('Test Patient A','2000-01-01','0000000000'),('Test Patient B','1985-06-15','0000000001'),('Test Patient C','1992-10-20','0000000002')]; [print(c, patient_key(*c)) for c in cases]"
```

The processes produced different values:

| Input | Process 1 | Process 2 |
|---|---:|---:|
| Test Patient A, 2000-01-01, 0000000000 | 3242122162529220046 | -3655670822384592621 |
| Test Patient B, 1985-06-15, 0000000001 | -1768391114327211173 | 3031704806996970874 |
| Test Patient C, 1992-10-20, 0000000002 | 7674464992300016295 | -5511283834300632918 |

The variation disproves cross-run stability. Python docs define `hash()` for hash-table use and say `str`/`bytes` hash values are salted per process; the data-model docs describe `object.__hash__` and the equality/hash contract. These docs do not promise a persistent identifier, so `hash()` is unsuitable for this nightly key.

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

Five tests cover repeatability, changed inputs/secrets, normalization, and missing-secret rejection. Both processes produced this same HMAC for the synthetic test record: `8b8e2c10590352a0382f3e7c3fd6138cc5fa0b87a8838d8491411e259ebfd063`. HMAC is pseudonymous, not anonymous; protect the secret and use unambiguous field serialization.

## 7. AI disclosure and trust

The case-pack labels its flawed outputs Copilot Chat (P1, P5), ChatGPT (P2, P4), and Claude (P3); these labels are not my personal use. Its dates were not supplied; I checked the artifacts on 4 December 2026. Decisions: P1 kept calendar comparison, rejected output; P2 replaced nonexistent API and rejected privacy claims; P3 kept explicit IST, rejected host-local result; P4 sanitized the prompt and rejected corruption diagnosis; P5 replaced `hash()` with HMAC. Pair 4 is paraphrased to remove identifying details and credentials.

My own AI use: ChatGPT setup help on 1 December (prompt not retained); ChatGPT project/debug/report assistance on 4 December (prompts reconstructed, not transcripts); and Codex brief audit, editing, and repository assistance on 4 December. I checked suggestions against local evidence and the brief. The separate `ai-disclosure-log.md` records these interactions and decisions in more detail.

Although fictional, Pair 4 still breached the stated data rule: an AWS access-key ID and secret access key are credentials, and masking in a prompt would not establish that a disclosed key is safe. Rotate/revoke any real exposed credential and use an approved secret store. Pair 2 is an API error, not a vulnerability. I least trust ChatGPT’s legal/privacy answer; the Act check is not legal advice.

## 8. Five rules for prompting about health-software code

1. **Specify the environment.** State language, runtime, library, and version. Pair 2 assumed a pandas anonymization method that did not exist in the API; versioned documentation would have caught it before coding.
2. **Define inputs and business rules.** State schema, formats, timezone, calendar boundaries, invalid values, and outputs. Pairs 1 and 3 show age or clinic-time rules change results.
3. **Protect patient information and credentials.** Pair 4 included identity, ABHA and phone identifiers, test results, a revealing filename, AWS credentials, and an internal URL; case-pack synthetic data does not excuse unsafe handling.
4. **Require tests.** Test original and corrected code, including boundary, invalid, and empty cases; preserve commands and outputs. Pairs 1–5 show why explanations need execution evidence.
5. **Challenge privacy, security, and infrastructure claims.** Pair 2 aggregation did not prove anonymity; Pair 5 hash was unstable; Pair 4 status did not diagnose production. Cite documents and state limits.

## References checked (4 December 2026)

- [Python 3.12 datetime](https://docs.python.org/3.12/library/datetime.html), [hash](https://docs.python.org/3.12/library/functions.html#hash), and [data model](https://docs.python.org/3.12/reference/datamodel.html#object.__hash__)
- [pandas 2.2.3 DataFrame API](https://pandas.pydata.org/pandas-docs/version/2.2.3/reference/frame.html)
- [MDN JavaScript Date](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Date)
- [Digital Personal Data Protection Act, 2023 (MeitY PDF)](https://www.meity.gov.in/static/uploads/2024/06/2bf1f0e9f04e6fb4f8fef35e82c42aa5.pdf)
- [NGINX request-body limit documentation](https://nginx.org/en/docs/http/ngx_http_core_module.html#client_max_body_size), [NGINX security advisory](https://nginx.org/en/security_advisories.html), and [NVD CVE-2026-118899](https://nvd.nist.gov/vuln/detail/CVE-2026-118899)
