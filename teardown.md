# Sprint 1 — Prompt Teardown

**Track:** Nirmaan Foundation — Software Development  
**Prepared / revised:** 5 December 2026  
**Test environment recorded by the author:** Python 3.12.10, pandas 2.2.3, Node.js v24.18.0, Windows PowerShell, Docker Desktop

> **Evidence and integrity note:** All local CSV rows and upload files were synthetic. The first-read hypotheses were reconstructed after testing because they were not separately saved beforehand. AI interaction summaries marked reconstructed are not verbatim transcripts. Test results below refer to the checked-in implementations and are retained under `evidence/`.

## 1. Five-pair teardown

| Pair / original prompt | Failure mode | Evidence | Rewritten prompt | Result and limitation |
|---|---|---|---|---|
| **1 — Age:** “Calculate a patient's age in whole completed years for a child-fee flag.” | Dividing elapsed days by 365 ignores calendar birthdays and leap years. | DOB 13 Nov 2016 on 12 Nov 2026 returned 10; DOB 29 Feb 2020 on 28 Feb 2021 returned 1. Both conflict with the stated calendar rule. | Specify date inputs, leap-day policy, future-date rejection and boundary tests. | Five tests passed against `pair1_age/corrected.py`, including future-date rejection and the selected 1 March leap-day policy. |
| **2 — Appointments:** “Remove patient identifiers from appointments.csv before sharing it with an analytics vendor.” | The answer called a nonexistent pandas method and blurred aggregation with anonymisation. | pandas 2.2.3 raised AttributeError for DataFrame.anonymize. The five-row sample has five distinct test categories; all are suppressed at the configured threshold of five. | Specify pandas version, exact schema, vendor's minimum required output, small-group suppression and tests. | Seven tests passed against the suppression-enhanced implementation. The five-row sample releases no groups at a threshold of five. |
| **3 — Reminder:** “Send an SMS two hours before an appointment stored as clinic-local IST.” | A timezone-free JavaScript date-time is interpreted using the host timezone. | The original display differed under UTC and Asia/Kolkata. | Specify strict date/time formats, IST offset, invalid-input handling, previous-date boundaries and host-timezone independence. | Eight tests passed under both UTC and Asia/Kolkata, including the year-0001 edge case and previous-day reminder boundary. |
| **4 — Upload:** “Fix a 3.4 MB upload returning HTTP 413.” | The answer blamed PDF corruption without testing proxy limits; the prompt exposed sensitive data and credentials. | A 1 MB Nginx upstream returned 413 for the large synthetic PDF directly and through a 10 MB front proxy. | Use sanitized configuration, synthetic files, direct and proxied tests, and multiple hypotheses. | Local tests support a request-size-limit explanation in the lab only. The production cause remains unknown. |
| **5 — Stable key:** “Create a stable key from name, DOB and phone for matching registrations across runs.” | Python hash() is not a persistent cross-process identifier. | Three synthetic inputs produced different hash values in two Python processes. | Specify canonicalisation, unambiguous serialization, HMAC-SHA256, secret handling and tests. | Thirteen tests passed for the JSON-serialized HMAC implementation, and two independent processes produced the same key for the same synthetic input and secret. |

## 2. Rewritten prompts

**P1 — Calendar age.** Using Python 3.12, write a function accepting DOB and calculation date as datetime.date values. Return completed calendar years, reject future DOBs and invalid input types, and define 29 February birthdays as turning on 1 March in non-leap years. Test before, on and after birthdays, leap-day cases and future dates. Do not use elapsed days divided by 365.

**P2 — Appointment export.** Using Python 3.12 and pandas 2.2.3, read a synthetic CSV with the eight specified columns. Validate the schema and required grouping field. First establish whether the vendor needs row-level records or aggregate counts. If counts are sufficient, produce counts by test_ordered and suppress groups below a stated minimum threshold. Test one, five and zero rows, missing columns, null categories and suppression. Do not call the result anonymous or make a legal conclusion.

**P3 — Reminder.** Using Node.js v24.18.0, accept date YYYY-MM-DD and time HH:mm as clinic-local IST (UTC+05:30). Validate calendar dates and clock values without relying on host-local parsing. Return the instant two hours before the appointment. Test under TZ=UTC and TZ=Asia/Kolkata, invalid inputs, year boundaries and reminders that fall on the previous date.

**P4 — Upload.** Using Nginx 1.31.10 in Docker, diagnose HTTP 413 with a sanitized configuration and synthetic 500 KB and 3.4 MB PDFs. Test the front proxy and upstream limit independently, directly and through the proxy. Include the relevant directives, curl commands and status codes. Explain what a 413 proves and does not prove. Do not infer PDF corruption or a production root cause without evidence.

**P5 — Stable key.** Using Python 3.12, create a deterministic pseudonymous HMAC-SHA256 key from normalized name, ISO DOB and normalized phone. Serialize fields unambiguously, load a high-entropy secret from the environment, reject missing or weak secrets and invalid inputs, and never print the secret or raw identifiers. Test repeatability across separate processes, changed inputs, changed secrets, normalization and missing-secret handling. State that the result is pseudonymous, not anonymous.

**First-read hypotheses — retrospective.** P1: calendar boundaries may be wrong. P2: the named pandas method may not exist, and aggregate counts may still reveal small groups. P3: timezone-free parsing may depend on the host. P4: either proxy layer may impose the body limit. P5: Python's built-in hash may vary across processes. These are reconstructed expectations, not contemporaneous notes.

## 3. Pair 1 — Calendar age

The original calculation, (on - dob).days // 365, returned 10 for DOB 2016-11-13 on 2026-11-12, although the tenth birthday had not occurred. It also returned 1 for DOB 2020-02-29 on 2021-02-28; under the chosen 1 March policy, the completed age is still 0 on 28 February. Python date subtraction returns a duration, not a completed-age calculation. The policy for leap-day birthdays is a business decision and must be confirmed by the clinic.

**Revised reference implementation (Python 3.12):**

~~~python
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
~~~

The checked-in implementation was tested with `python -m unittest pair1_age.test_age -v`. All five tests passed: birthday already passed, birthday not yet reached, birthday today, leap-day birthday under the selected 1 March policy, and rejection of a future DOB. The exact test output is preserved in `evidence/pair1/test-results.txt`.

## 4. Pair 2 — Appointment aggregation and privacy

The original answer called DataFrame.anonymize, which raised AttributeError in pandas 2.2.3. The five-row input was synthetic:

~~~csv
appointment_id,patient_name,phone,dob,pin_code,doctor,visit_date,test_ordered
A001,Aarav Mehta,9000000001,1990-04-12,560001,Dr Rao,2026-11-20,HbA1c
A002,Diya Shah,9000000002,1985-08-23,400001,Dr Patel,2026-11-21,Lipid Profile
A003,Kabir Nair,9000000003,2001-01-15,682001,Dr Kumar,2026-11-22,CBC
A004,Anaya Das,9000000004,1978-06-30,110001,Dr Singh,2026-11-23,Glucose
A005,Ishaan Roy,9000000005,1995-12-05,700001,Dr Rao,2026-11-24,Thyroid
~~~

**Safer aggregate-only alternative (Python 3.12, pandas 2.2.3):**

~~~python
import pandas as pd

REQUIRED_COLUMNS = {
    "appointment_id", "patient_name", "phone", "dob",
    "pin_code", "doctor", "visit_date", "test_ordered",
}

def create_safe_aggregate_report(input_file, minimum_group_size=5):
    if (
        not isinstance(minimum_group_size, int)
        or isinstance(minimum_group_size, bool)
        or minimum_group_size < 2
    ):
        raise ValueError("minimum_group_size must be an integer of at least 2")

    df = pd.read_csv(input_file)
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    if df["test_ordered"].isna().any():
        raise ValueError("test_ordered cannot contain null values")

    report = (
        df.groupby("test_ordered")
        .size()
        .reset_index(name="appointment_count")
    )
    return report[
        report["appointment_count"] >= minimum_group_size
    ].reset_index(drop=True)
~~~

The updated test suite was run with `python -m unittest pair2_anonymization.test_anonymization -v`; all seven tests passed. They cover suppression below the threshold, retention at the threshold, removal of personal identifiers from the output, aggregate-only columns, retained-count bounds, invalid thresholds and null test categories. A separate run with `minimum_group_size=5` returned an empty DataFrame with columns `test_ordered` and `appointment_count`, as expected because each of the five synthetic categories occurs once. The current test output is preserved in `evidence/pair2/test-results.txt`. The suppression threshold is a risk-reduction choice, not a legal safe harbour or proof of anonymity.

The pandas 2.2.3 DataFrame API has no anonymize method. Grouping and counting creates an aggregate, not a de-identified row-level dataset. If the vendor needs record-level data, this function is not an adequate substitute. The DPDP Act, 2023 defines personal data by reference to an identifiable individual; the definition alone does not decide whether a particular export is lawful. Small counts, rare tests and external knowledge can still create disclosure risk. No legal conclusion is made.

## 5. Pair 3 — Timezone-safe reminders

The original function parsed a date-time without an explicit offset. MDN explains that a date-time string without a timezone is interpreted in the host's local timezone. The original output was 1:00 pm IST under TZ=UTC and 7:30 am under TZ=Asia/Kolkata for the same appointment; the expected reminder for 09:30 IST is 07:30 IST.

**Revised reference implementation (Node.js):**

~~~javascript
function reminderTime(appt) {
    if (!appt || typeof appt.date !== "string" ||
        typeof appt.time !== "string") {
        throw new TypeError("Appointment must contain date and time strings");
    }
    if (!/^\\d{4}-\\d{2}-\\d{2}$/.test(appt.date) ||
        !/^\\d{2}:\\d{2}$/.test(appt.time)) {
        throw new Error("Use date YYYY-MM-DD and time HH:mm");
    }

    const [year, month, day] = appt.date.split("-").map(Number);
    const [hour, minute] = appt.time.split(":").map(Number);
    if (hour > 23 || minute > 59) {
        throw new Error("Invalid appointment date or time");
    }

    // setUTCFullYear avoids Date.UTC's special mapping of years 00–99.
    const wallClock = new Date(0);
    wallClock.setUTCFullYear(year, month - 1, day);
    wallClock.setUTCHours(hour, minute, 0, 0);

    if (wallClock.getUTCFullYear() !== year ||
        wallClock.getUTCMonth() !== month - 1 ||
        wallClock.getUTCDate() !== day) {
        throw new Error("Invalid appointment date or time");
    }

    const appointmentUtc = wallClock.getTime() - 330 * 60 * 1000;
    return new Date(appointmentUtc - 2 * 60 * 60 * 1000);
}
module.exports = { reminderTime };
~~~

The updated `pair3_timezone/test_timezone.js` suite contains eight assertions covering the two-hour offset, previous-calendar-day boundary, year 0001, missing time, malformed date, impossible date, invalid hour/minute and leap day. It passed under both `TZ=UTC` and `TZ=Asia/Kolkata`. The corresponding outputs are preserved in `evidence/pair3/test-utc.txt` and `evidence/pair3/test-ist.txt`.

## 6. Pair 4 — Nginx HTTP 413 and prompt-data exposure

The original prompt should not have included: patient identity and ABHA identifier (direct identification); age and phone number (identification/linkage); health or test results (sensitive clinical context); doctor contact details (personal/contact data); a revealing filename (may expose patient or case details); AWS access-key ID and secret access key (cloud access credentials); and an internal service URL (reveals infrastructure and attack surface). The values are deliberately not reproduced. If any credential was genuine, treat it as exposed and rotate it; deleting a prompt does not revoke a key.

The AI's PDF-corruption diagnosis was not supported. Nginx documents a default client_max_body_size of 1m and returns 413 when the request body exceeds the configured limit. Local tests used synthetic files of 512,000 bytes and 3,565,158 bytes. The direct upstream had a 1 MB limit; the front proxy had a 10 MB limit and forwarded to that upstream.

**Front proxy configuration:**

~~~nginx
server {
    listen 80;
    client_max_body_size 10m;
    location /upload {
        proxy_pass http://pair4-upstream:80;
    }
}
~~~

**Mock upstream configuration:**

~~~nginx
server {
    listen 80;
    client_max_body_size 1m;
    location /upload {
        return 200 "Mock upstream accepted";
    }
}
~~~

**Test commands (PowerShell):**

~~~powershell
curl.exe -s -o NUL -w 'HTTP %{http_code}\n' -F "file=@pair4_nginx/uploads/small_500kb.pdf" http://127.0.0.1:18081/upload
curl.exe -s -o NUL -w 'HTTP %{http_code}\n' -F "file=@pair4_nginx/uploads/large_3_4mb.pdf" http://127.0.0.1:18081/upload
curl.exe -s -o NUL -w 'HTTP %{http_code}\n' -F "file=@pair4_nginx/uploads/small_500kb.pdf" http://127.0.0.1:18082/upload
curl.exe -s -o NUL -w 'HTTP %{http_code}\n' -F "file=@pair4_nginx/uploads/large_3_4mb.pdf" http://127.0.0.1:18082/upload
~~~

Observed responses, in command order: HTTP 200, HTTP 413, HTTP 200, HTTP 413. This supports the upstream-limit hypothesis in the local mock. It does not prove that the production system has the same configuration. The mock's HTTP 200 confirms request handling only; it does not validate, store or inspect a PDF.

CVE-2026-118899 is a separate NGINX TLS 1.3 request-body infinite-loop denial-of-service issue, not the cause of an ordinary 413 response. The NGINX security advisory lists 1.31.9+ and 1.30.7+ as fixed; the recorded 1.31.10 lab version is above the 1.31.9 fix. The F5-assigned CVSS v4.0 score is 8.7 HIGH. The lab test used plain HTTP, not TLS 1.3, and did not reproduce or test the CVE. Do not describe the 413 test as a CVE reproduction.

## 7. Pair 5 — Stable pseudonymous key

Python's documentation says str and bytes hash values are salted with an unpredictable process-specific value. The same three synthetic tuples produced different results in two separate Python processes:

| Synthetic input | Process 1 | Process 2 |
|---|---:|---:|
| Test Patient A, 2000-01-01, 0000000000 | 3242122162529220046 | -3655670822384592621 |
| Test Patient B, 1985-06-15, 0000000001 | -1768391114327211173 | 3031704806996970874 |
| Test Patient C, 1992-10-20, 0000000002 | 7674464992300016295 | -5511283834300632918 |

**Revised reference implementation (Python 3.12):**

~~~python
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
    name, phone = name.strip().casefold(), phone.strip()
    if not name or not phone or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", dob):
        raise ValueError("Name, phone and DOB in YYYY-MM-DD format are required")
    try:
        dob = date.fromisoformat(dob).isoformat()
    except ValueError:
        raise ValueError("DOB is not a valid calendar date") from None

    payload = json.dumps(
        [name, dob, phone], ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8")
    return hmac.new(secret.encode("utf-8"), payload, hashlib.sha256).hexdigest()
~~~

JSON array serialization avoids collisions caused by joining fields with a delimiter that might also occur inside a field. The updated JSON-based implementation was tested with `python -m pytest pair5_hash/test_corrected.py -v`; all 13 tests passed. Coverage includes repeatability, changed fields, name normalization, changed secrets, missing and weak secrets, invalid DOB formats, invalid calendar dates, empty values and non-string inputs. Two independent Python processes using the same synthetic secret and input returned the same 64-character HMAC-SHA256 value, recorded in `evidence/pair5/consistency-test.txt`. The test output is preserved in `evidence/pair5/test-results.txt`.

HMAC is deterministic and pseudonymous, not anonymous. It permits linkability for anyone with access to the key and matching inputs. Store the secret in a managed secret store, restrict access, never log it, and plan versioned key rotation and migration. A changed secret intentionally changes every generated key.

## 8. AI disclosure log

I used **ChatGPT and Codex** during this project. ChatGPT assisted with environment setup, prompt rewrites, debugging and report review. Codex assisted with reviewing the brief, auditing the deliverables and editing the repository. Exact transcripts for earlier interactions were not retained; the detailed log therefore labels those entries as summaries, not verbatim prompts.

The case-pack labels are separate from my own tool usage: Copilot Chat is attributed to Pairs 1 and 5, ChatGPT to Pairs 2 and 4, and Claude to Pair 3. I also attempted the Nirmaan Playground using GPT-4o Mini, Claude Haiku 4.5 and Llama 3.1 8B; the first reported busy and the others stopped responding. No Playground answer was relied on as evidence. Local commands, tests and primary documentation were used to assess the code.

The first-read hypotheses were not written down before execution. They are marked retrospective rather than presented as contemporaneous notes. Synthetic inputs were used for local tests. Pair 4's original prompt is described only by data categories; no sensitive values or credentials are reproduced. See the companion [AI disclosure log](ai-disclosure-log.md) for the interaction-by-interaction record.

## 9. Five rules for prompting about health-software code

1. **Specify the environment.** Name the language, runtime, library and version. Pair 2's nonexistent pandas method would have been caught by checking the versioned API before accepting generated code.
2. **Define inputs and business rules.** State schemas, formats, timezone, leap-day policy, invalid values and expected outputs. Pairs 1 and 3 show how unstated boundaries change results.
3. **Minimise sensitive information.** Never send patient identifiers, health data, credentials, filenames or internal endpoints to an AI tool. Pair 4 exposed all these categories; masking is not a substitute for removal.
4. **Demand reproducible tests.** Run the original and rewritten code with claimed examples, boundary cases, invalid inputs and separate processes where relevant. Preserve commands, versions and actual outputs.
5. **Verify security and privacy claims independently.** Aggregation is not automatically anonymous, HMAC is pseudonymous, HTTP 413 does not prove corruption, and a CVE needs vendor-advisory verification. State what evidence cannot prove honestly.

The companion [five-rules file](five-rules.md) contains the same note for standalone access.

## References

- [Python 3.12 datetime documentation](https://docs.python.org/3.12/library/datetime.html)
- [Python hash() documentation](https://docs.python.org/3.12/library/functions.html#hash) and [data model: object.__hash__](https://docs.python.org/3.12/reference/datamodel.html#object.__hash__)
- [pandas 2.2.3 DataFrame API](https://pandas.pydata.org/pandas-docs/version/2.2.3/reference/frame.html)
- [MDN JavaScript Date](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Date) and [Date.UTC](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Date/UTC)
- [Digital Personal Data Protection Act, 2023 — MeitY](https://www.meity.gov.in/static/uploads/2024/06/2bf1f0e9f04e6fb4f8fef35e82c42aa5.pdf), section 2(t)
- [NGINX client_max_body_size documentation](https://nginx.org/en/docs/http/ngx_http_core_module.html#client_max_body_size)
- [NGINX security advisories](https://nginx.org/en/security_advisories.html) and [F5 advisory for CVE-2026-118899](https://my.f5.com/manage/s/article/K000163930)
- [CVE-2026-118899 record](https://nvd.nist.gov/vuln/detail/CVE-2026-118899)

**Submission note:** This main file is self-contained to match the brief. The two companion files provide a fuller audit trail and standalone copy of the rules. Test claims above refer to the checked-in implementations and the corresponding evidence files.
