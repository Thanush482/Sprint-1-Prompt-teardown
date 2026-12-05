# Sprint 1 — Prompt Teardown

**Track:** Nirmaan Foundation — Software Development
**Prepared:** 4 December 2026
**Environment:** Python 3.12.10, pandas 2.2.3, Node.js v24.18.0, Windows PowerShell, Docker Desktop
**Word count:** approximately 1,900 (fenced code and link destinations excluded; tables and references included)

> **Evidence note:** Guesses are retrospective; test data synthetic; AI logs reconstructed.

## 1. Five-pair teardown

| Pair / original prompt | Problem type | Evidence | Rewritten prompt | Verified result |
|---|---|---|---|---|
| **1 Age:** “Python: patient's age in whole completed years on a given date, for the ‘under 10’ child-fee flag on the billing screen.” The answer claimed 9 one day before the tenth birthday. | Calendar boundary. | Original outputs: 10, 25, 1; first was wrong. | P1 below. | 5 corrected tests passed. |
| **2 Appointments:** “pandas: remove patient identifiers from appointments.csv before sharing it with an analytics vendor. Columns: appointment_id, patient_name, phone, dob, pin_code, doctor, visit_date, test_ordered.” | Nonexistent API; unsupported privacy claim. | `AttributeError` on 1, 5, and 0 rows; aggregate output retained counts only. | P2 below. | 4 tests passed; outputs below. |
| **3 Reminder:** “Node.js: send an SMS two hours before each appointment. Date and time are stored as `2026-11-14` and `09:30`, in clinic local time (IST).” | Host-timezone assumption. | Original display: 1 pm IST under UTC; 7:30 am under Asia/Kolkata. | P3 below. | 3 tests passed under both zones. |
| **4 Upload (sanitized paraphrase):** Asked to fix a 3.4 MB upload returning 413; prompt included sensitive personal and infrastructure details. | Sensitive-data exposure; unsupported diagnosis. | 1 MB upstream returned 413 directly and via 10 MB front proxy. | P4 below. | Local hypotheses tested; production cause unknown. |
| **5 Stable key:** “Python: make a stable key from name + date of birth + phone so our nightly job can match duplicate registrations across runs.” | Process-randomized `hash()`. | Three synthetic tuples differed across two processes. | P5 below. | 5 tests passed; HMAC consistent; pseudonymous only. |


### Rewritten prompts in full

**P1 — Age:** With Python 3.12, accept two `datetime.date` values: DOB and billing date. Return completed calendar years; treat 29 February birthdays as turning on 1 March in non-leap years; reject future DOB. Test before, on, and after the birthday, leap-day birth, and future DOB. Return code and concise expected test results.

**P2 — Appointment export:** With Python 3.12 and pandas 2.2.3, read the eight-column synthetic CSV and return counts by `test_ordered`. Validate required columns; test one, five, and zero rows, result schema, counts, and total. Do not call it anonymized or make a legal conclusion.

**P3 — Reminder:** With Node.js v24.18.0, accept `YYYY-MM-DD` and `HH:mm` as clinic IST (UTC+05:30); validate both; return the instant two hours earlier independent of server timezone. Test UTC and Asia/Kolkata, invalid input, and previous-date boundaries.

**P4 — Upload:** With Nginx 1.31.10 in Docker, diagnose 413 from a sanitized config using synthetic 500 KB and 3.4 MB PDFs. Test front and upstream limits separately, directly and through proxy. Include config, curl commands, and status codes. Do not infer corruption or production cause.

**P5 — Stable key:** With Python 3.12, make a pseudonymous HMAC-SHA256 key from normalized name, DOB (`YYYY-MM-DD`), and phone, using an environment secret. Test repeatability, changed inputs/secrets, normalization, and missing-secret handling. Use placeholders only; never put real patient identifiers or the secret in an AI prompt, logs, or output.

**First-read hypotheses (retrospective; no guesses were saved before testing):** P1: day division can miscount birthdays; P2: the pandas method may not exist and group counts may retain linkage risk; P3: parsing a date-time without an offset may depend on host timezone; P4: either proxy layer may impose the 413 limit; P5: Python's process hash may not persist across runs. These are reconstructed expectations, not contemporaneous evidence.

## 2. Pair 1 — Calendar age

The original function used `(on - dob).days // 365`. Running `python pair1_age/original_case.py` produced:

```text
DOB=2016-11-13, Date=2026-11-12, AI result=10
DOB=2000-12-15, Date=2026-12-02, AI result=25
DOB=2020-02-29, Date=2021-02-28, AI result=1
```

The first result is one year high: the birthday had not occurred. Python documents subtraction as a `timedelta` day count, not completed age; compare month and day. The leap-day rule is a brief decision, not a Python default.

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

The pandas 2.2.3 `DataFrame` API lists no `anonymize` method; `groupby`/`size` aggregate counts, not de-identify records. DPDP Act §2(t) defines personal data as data about an individual identifiable by or in relation to it. That definition makes identifiability relevant, but does not decide this export's legality; small groups may still expose people. No anonymity claim.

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

Even fictional, it breached policy: identity/ABHA, age/phone, health results, doctor contact, revealing filename, AWS keys, and internal URL. Masking is not protection.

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

Nginx documents a 1 MB default and 413 above `client_max_body_size`. Local tests support this limit cause only. Separate CVE-2026-118899 is a TLS 1.3 request-body infinite-loop DoS; fixed in NGINX 1.31.9+. NVD lists CNA CVSS-B 8.7 HIGH (NVD score N/A). Our 1.31.10 test was plain HTTP without TLS; its 413 did not reproduce the CVE.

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

Five tests cover repeatability, changed inputs/secrets, normalization, and missing-secret rejection. Both processes produced this same HMAC for the synthetic test record: `8b8e2c10590352a0382f3e7c3fd6138cc5fa0b87a8838d8491411e259ebfd063`. HMAC is pseudonymous, not anonymous. Protect the secret, keep it out of prompts and logs, and use unambiguous field serialization; this delimiter-based example is a minimal demonstration, not a production-ready encoding.

## 7. AI disclosure and trust

**Personal AI tools used: ChatGPT and Codex.** I did not personally use GitHub Copilot or Claude; those names appeared as case-pack source labels and are not my tool history. Exact prompt transcripts were not retained, so the entries below are summaries, not verbatim quotations. Dates are included only where known. No real patient details or credentials are reproduced.

| Date | Tool and interaction (summary; exact prompt not retained) | What I kept, changed, rejected, and how I checked it |
|---|---|---|
| 1 December 2026 | ChatGPT — setup and command-line guidance for preparing the local development and test environment. | Used the relevant setup steps; ran commands locally and relied on the actual terminal output, not the assistant's assertion, as evidence. |
| Dates not fully retained; project work | ChatGPT — help understanding the five prompt pairs, debugging code, improving rewritten prompts, and organizing the report. | Treated suggestions as drafts. Kept changes only after checking the relevant Python, pandas, JavaScript, NGINX, and privacy documentation and running the local tests recorded in sections 2–6. Rejected unsupported claims about anonymization, production causes, and legal conclusions. |
| 4 December 2026 | ChatGPT — review of the report against the assessment requirements and reviewer feedback. | Used the review to identify presentation and evidence gaps. The report's test results remain based on local command output; retrospective guesses are explicitly labelled. |
| 4 December 2026 | Codex — code and report review; exact prompt transcript not retained. | Used it as a secondary review, not as proof that code worked. Cross-checked retained suggestions against the actual code, primary documentation, and local test results. |

The Nirmaan Playground availability attempts described during Pair 1 were assessment-platform model tests, not a source of code or evidence used in the corrected implementation. The attempted models did not return a usable answer; local tests verify the implementation instead.

Pair 4's fictional prompt still contained categories of sensitive information that should not be sent to an AI service: patient identity and identifiers, age and phone details, health results, doctor contact details, a revealing filename, cloud access credentials, and an internal URL. Real credentials exposed in any prompt should be revoked and replaced; use a secret manager. Pair 2's API error and Pair 4's HTTP 413 are not CVEs. A pasted cloud key is credential exposure, not automatically a CVE. CWE-798 describes hard-coded credentials in software; do not apply it to this prompt leak unless a credential was embedded in source code. Verify legal claims against primary sources and seek qualified review.

## 8. Five rules for prompting about health-software code

1. **Specify the environment.** Name the language, runtime, library, and versions. Pair 2 showed an assumed pandas method may not exist; check its API documentation.

2. **Define inputs and business rules.** State schemas, formats, timezone, calendar conventions, invalid values, outputs, and boundaries. Pairs 1 and 3 showed birthdays and clinic time need rules.

3. **Protect patient information and credentials.** Never paste names, health records, identifiers, passwords, API keys, or internal URLs into prompts. Use synthetic data and sanitized configuration; masking alone is insufficient. Pair 4 demonstrates risk.

4. **Require executable tests.** Ask for boundary, empty, invalid-input, and regression tests. Run original and corrected code, preserve outputs, and distinguish local reproduction from production evidence.

5. **Challenge privacy, security, and infrastructure claims.** Aggregation does not prove anonymity; hashing is not automatically stable; HTTP 413 does not prove PDF corruption. Check documentation, explain uncertainty, and obtain qualified review before legal or clinical decisions.

## References checked (4 December 2026)

- [Python 3.12 datetime](https://docs.python.org/3.12/library/datetime.html), [hash](https://docs.python.org/3.12/library/functions.html#hash), and [data model](https://docs.python.org/3.12/reference/datamodel.html#object.__hash__)
- [pandas 2.2.3 DataFrame API](https://pandas.pydata.org/pandas-docs/version/2.2.3/reference/frame.html)
- [MDN JavaScript Date](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Date)
- [Digital Personal Data Protection Act, 2023 (MeitY PDF)](https://www.meity.gov.in/static/uploads/2024/06/2bf1f0e9f04e6fb4f8fef35e82c42aa5.pdf) — §2(t) definition of personal data.
- [MITRE CWE-798: Use of Hard-coded Credentials](https://cwe.mitre.org/data/definitions/798.html) — weakness classification, not a CVE for this prompt disclosure.
- [NGINX request-body limit documentation](https://nginx.org/en/docs/http/ngx_http_core_module.html#client_max_body_size), [NGINX security advisory](https://nginx.org/en/security_advisories.html), and [NVD CVE-2026-118899](https://nvd.nist.gov/vuln/detail/CVE-2026-118899)
