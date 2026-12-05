# AI Disclosure Log — Sprint 1

**Project:** Nirmaan Foundation — Software Development Track  
**Prepared / revised:** 5 December 2026  
**Personal AI tools used:** ChatGPT and Codex

## Purpose and record quality

This log records how AI tools contributed to the work, what was retained or rejected, and what evidence was used to check their suggestions. Some earlier interaction details are reconstructed summaries because exact prompt transcripts were not retained. They are not represented as verbatim prompts. The rewritten prompts in the main report are the final documented versions, not a claim that every earlier chat message has been preserved.

The case-pack source labels are distinct from my own tool usage: the assessment material attributes Pairs 1 and 5 to Copilot Chat, Pair 2 and 4 to ChatGPT, and Pair 3 to Claude. These labels describe the supplied case material, not a claim that I personally used all three tools.

## 1. Personal AI-use record

| Date | Tool | Interaction / assistance | Decision and human verification |
|---|---|---|---|
| 1 Dec 2026 | ChatGPT | Setup help for PowerShell, Python virtual environment and Docker. Exact setup prompts were not retained. | Followed relevant setup guidance and checked commands locally. |
| 4 Dec 2026 | ChatGPT | Pair 1 prompt and calendar-age implementation discussion. | Retained calendar comparison and explicit leap-day policy. Retained the checked-in implementation after five tests passed, including future-DOB rejection and the 1 March leap-day policy. |
| 4 Dec 2026 | ChatGPT | Pair 2 pandas aggregation and privacy discussion. | Rejected the nonexistent DataFrame.anonymize method and any claim that aggregation proves anonymity. Added a small-group suppression variant; its seven-test suite passed. |
| 4 Dec 2026 | ChatGPT | Pair 3 IST reminder conversion and timezone debugging. | Retained explicit IST-to-UTC conversion. Later review identified Date.UTC's special handling of years 00–99; the eight-assertion suite passed in both timezones. |
| 4 Dec 2026 | ChatGPT | Pair 4 Nginx 413 troubleshooting using synthetic PDFs and sanitized configuration. | Kept separate front-proxy and upstream hypotheses. Rejected PDF corruption as an unsupported diagnosis. Sensitive values were not copied into this log. |
| 4 Dec 2026 | ChatGPT | Pair 5 stable pseudonymous key discussion using HMAC-SHA256. | Rejected Python hash() as a persistent key. Added JSON array serialization and stronger secret validation; the 13-test suite passed and the two-process check matched. |
| 4 Dec 2026 | ChatGPT | Debugging and report-review assistance across the Python, Node.js and Nginx work. | Used commands and local outputs rather than treating generated explanations as proof. Interaction details are summarized, not verbatim. |
| 4 Dec 2026 | Codex | Review of the official brief, audit of the deliverables and repository editing. | Used the brief as the scope reference. Applied content and structure changes; final correctness still depends on the tests and evidence described in the main report. |
| 4 Dec 2026 | Nirmaan Playground | Attempted the P1 rewritten prompt with GPT-4o Mini, Claude Haiku 4.5 and Llama 3.1 8B. | GPT-4o Mini reported busy; Claude and Llama stopped responding, including a retry. No Playground answer was used as implementation or test evidence. |

## 2. What was checked independently

- **Pair 1:** Original output and calendar boundary cases were run locally. Five tests passed against the checked-in `pair1_age/corrected.py`, including future-DOB rejection and the selected 1 March leap-day policy. The captured output is in `evidence/pair1/test-results.txt`.
- **Pair 2:** The original DataFrame.anonymize call raised AttributeError with pandas 2.2.3. The suppression-enhanced implementation passed seven tests. The five-row sample returns no groups at a threshold of five; the current test output is in `evidence/pair2/test-results.txt`.
- **Pair 3:** The original result differed under TZ=UTC and TZ=Asia/Kolkata. The updated eight-assertion suite passed under both UTC and Asia/Kolkata, including year 0001 and a previous-calendar-day reminder boundary. Outputs are in `evidence/pair3/test-utc.txt` and `evidence/pair3/test-ist.txt`.
- **Pair 4:** Synthetic 500 KB and 3.4 MB files were sent directly to a mock upstream and through a front proxy. The observed responses were 200, 413, 200 and 413. This supports the local upstream-limit hypothesis only; it does not identify the production cause or test the TLS vulnerability.
- **Pair 5:** Three synthetic tuples produced different Python hash() values across two processes. The JSON-serialized HMAC implementation passed 13 tests, and two independent processes produced the same key for the same synthetic input and secret. Current output is in `evidence/pair5/test-results.txt` and `evidence/pair5/consistency-test.txt`.

## 3. Data protection and security decisions

- Synthetic appointment rows and synthetic upload files were used for local testing.
- Pair 4's original prompt included categories of patient identity, ABHA identifier, age, phone number, health/test results, doctor contact details, a revealing filename, AWS access credentials and an internal service URL. Values are deliberately omitted here.
- The available record does not establish whether every original Pair 4 value was synthetic or production data. I make no claim that the original prompt contained no real personal or confidential information.
- Any credential that was genuine must be treated as exposed and rotated. Removing a prompt does not revoke a credential.
- Aggregated counts and HMAC values are not described as proof of anonymity. No legal conclusion is made about sharing health-related data.
- The revised HMAC example requires a high-entropy secret. The secret must be stored outside source code and logs, access-controlled and rotated under a documented migration plan.

## 4. Limitations and accountability

AI suggestions were treated as hypotheses, not evidence. Code behaviour was checked against local execution, test outputs and primary documentation. The test claims in the current report refer to the checked-in implementations; corresponding outputs are retained under `evidence/`.

The first-read hypotheses required by the brief were not separately recorded before execution. The report labels them retrospective; I have not recreated them as if they were contemporaneous notes.

The full technical analysis, commands, recorded outputs, rewritten prompts and five rules are in [teardown.md](teardown.md). This file is the expanded disclosure record, not a replacement for the self-contained main deliverable.
