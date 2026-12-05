# Sprint 1 — Prompt Teardown

This repository contains the five-pair prompt teardown, rewritten prompts, implementation reproductions, test suites, evidence, AI-use disclosure and five prompting rules.

## Main deliverable

- `teardown.md` — complete analysis, rewritten prompts, implementation examples, limitations and references.
- `ai-disclosure-log.md` — expanded record of AI assistance and independent verification.
- `five-rules.md` — standalone copy of the five prompting rules.
- `evidence/` — recorded test outputs, original failures and Nginx lab observations.
- `pair1_age/` through `pair5_hash/` — synthetic reproductions, corrected implementations and tests.

All patient-like records and upload files used for local testing are synthetic. The report distinguishes local test evidence from conclusions that cannot be established about a production system.

## Verification

Run the Python test suites from the repository root:

```powershell
python -m pytest -q
```

Expected result for the checked-in Python suites: **25 passed** (Pair 1: 5, Pair 2: 7, Pair 5: 13).

Run the timezone/date-boundary tests under both host timezones:

```powershell
$env:TZ = "UTC"
node .\pair3_timezone\test_timezone.js

$env:TZ = "Asia/Kolkata"
node .\pair3_timezone\test_timezone.js
```

Expected result: **8 assertions pass in each timezone**. The tests cover the IST conversion, previous-day boundary, year 0001, malformed and impossible dates, invalid times and leap day.

Pair 4's Docker/Nginx request-size experiments are documented in `evidence/pair4/`. They use synthetic files and mock services; they do not establish the cause of any production upload failure.

## Privacy and security notes

- Aggregation and small-group suppression reduce some disclosure risks but do not guarantee anonymity.
- HMAC-based keys are pseudonymous and linkable, not anonymous.
- The Pair 4 HTTP 413 lab test is separate from the cited TLS vulnerability and is not a CVE reproduction.
