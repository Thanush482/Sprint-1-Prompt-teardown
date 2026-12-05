# Five Rules for Prompting About Health-Software Code

1. **Specify the environment.** Name the language, runtime, library and version. Pair 2's nonexistent pandas method would have been caught by checking the versioned API before accepting generated code.
2. **Define inputs and business rules.** State schemas, formats, timezone, leap-day policy, invalid values and expected outputs. Pairs 1 and 3 show how unstated boundaries change results.
3. **Minimise sensitive information.** Never send patient identifiers, health data, credentials, filenames or internal endpoints to an AI tool. Pair 4 exposed all these categories; masking is not a substitute for removal.
4. **Demand reproducible tests.** Run the original and rewritten code with claimed examples, boundary cases, invalid inputs and separate processes where relevant. Preserve commands, versions and actual outputs.
5. **Verify security and privacy claims independently.** Aggregation is not automatically anonymous, HMAC is pseudonymous, HTTP 413 does not prove corruption, and a CVE needs vendor-advisory verification. State what evidence cannot prove honestly.
