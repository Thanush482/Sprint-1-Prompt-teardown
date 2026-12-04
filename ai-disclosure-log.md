# AI Disclosure Log — Sprint 1

**Project:** Nirmaan Foundation, Software Development Track
**Prepared:** 4 December 2026

The retained project record documents my ChatGPT use for setup and project assistance; this final audit and report edit also used Codex on 4 December 2026. Exact prompts for earlier interactions were not retained, so those entries are honest summaries. The case pack attributes its flawed answers to Copilot Chat (Pairs 1 and 5), ChatGPT (Pairs 2 and 4), and Claude (Pair 3); those are source labels, not my personal use. The main report logs each case-pack prompt and output separately, with Pair 4 sanitized.

| Date | My AI tool and interaction | Assistance received | Kept, changed or rejected | Evidence / outcome |
|---|---|---|---|---|
| 1 Dec 2026 (reconstructed summary) | ChatGPT setup help for PowerShell, Python virtual environment and Docker; exact prompt unavailable. | Setup commands and environment-check guidance. | Followed relevant steps and checked locally. | Environment checks; summary, not transcript. |
| 4 Dec 2026 (summary) | ChatGPT help rewriting Pair 1 prompt for Python calendar age, leap-day policy, future dates and boundary tests. | Calendar-based function and test suggestions. | Kept the calendar comparison; added future-DOB rejection. | Original output; 5 corrected tests passed. |
| 4 Dec 2026 (summary) | ChatGPT help rewriting Pair 2 prompt for synthetic CSV aggregation with pandas 2.2.3. | Schema-validation and aggregate-count approach. | Kept aggregation; rejected the nonexistent API and legal/anonymity claims. | `DataFrame.anonymize` raised `AttributeError`; 4 tests passed; Act consulted without legal conclusion. |
| 4 Dec 2026 (summary) | ChatGPT help rewriting Pair 3 prompt for two-hour IST reminders in different server timezones. | Explicit offset conversion and validation. | Kept the conversion; tested both host timezones. | Original output differed; corrected tests passed under UTC and Asia/Kolkata. |
| 4 Dec 2026 (summary) | ChatGPT help rewriting Pair 4 troubleshooting prompt; the rewrite used a sanitized scenario summary. | Considered Nginx and upstream size limits. | Removed patient, health, contact, filename, credential and internal-URL categories; rejected the unsupported corruption diagnosis. | Local Nginx test and separate mock-upstream test; production cause remains unknown. |
| 4 Dec 2026 (summary) | ChatGPT help rewriting Pair 5 prompt for stable pseudonymous matching keys. | HMAC-SHA256 and environment-secret approach. | Kept HMAC; documented secret-management and serialization risks. | Three original synthetic inputs differed across two processes; 5 corrected tests and independent-process HMAC check passed. |
| 4 Dec 2026 (reconstructed summary) | ChatGPT debugging, test-running and report review; exact prompts unavailable. | Troubleshooting and editing suggestions. | Applied after checking local behavior and the brief; summaries are not transcripts. | Test outputs and report checks. |
| 4 Dec 2026 (summary) | Codex review of the official brief, report edits, and repository update; interaction summarized from this conversation. | Identified submission-content and disclosure gaps, then revised the main report. | Applied changes against the brief and local evidence. | Final report audit and repository history. |
| 4 Dec 2026 | Nirmaan Playground; exact P1 rewritten prompt appears in `teardown.md`; tried GPT-4o Mini, Claude Haiku 4.5, and Llama 3.1 8B. | Requested Python implementation and concise expected test results. | No answer returned or used; corrected code evidence is from the local implementation and tests, not these failed runs. | GPT-4o Mini reported busy; Claude and Llama stopped responding, including one retry. |
| 4 Dec 2026 | Nirmaan AI Playground; the P1 rewritten prompt printed in `teardown.md` was sent to GPT-4o Mini, Claude Haiku 4.5, and Llama 3.1 8B. | Requested Python code and concise test expectations. | No answer was returned; did not claim or use an AI-generated result. | GPT-4o Mini reported busy; Claude and Llama stopped responding, including one retry. Corrected code was verified with local test evidence. |

## Data handling and limits

- The case pack identifies its people and figures as fictional. Its Pair 4 prompt still breached the stated company rule and is logged in sanitized form in the main report.
- Synthetic data was used for local appointment and upload tests.
- Aggregation and HMAC are not presented as proof of anonymity. No legal conclusion is made.

## Trust assessment

Based on this project, I would least trust the ChatGPT Pair 2 legal/privacy claim without checking primary legislation and obtaining appropriate expert review.
