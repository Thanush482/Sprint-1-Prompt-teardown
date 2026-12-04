# Five Rules for Prompting About Health-Software Code

1. **Specify the environment.** State language, runtime, library, and version. Pair 2 assumed a pandas anonymization method that did not exist in the API; versioned documentation would have caught it before coding.
2. **Define inputs and business rules.** State schema, formats, timezone, calendar boundaries, invalid values, and outputs. Pairs 1 and 3 show age or clinic-time rules change results.
3. **Protect patient information and credentials.** Pair 4 included identity, ABHA and phone identifiers, test results, a revealing filename, AWS credentials, and an internal URL; case-pack synthetic data does not excuse unsafe handling.
4. **Require tests.** Test original and corrected code, including boundary, invalid, and empty cases; preserve commands and outputs. Pairs 1–5 show why explanations need execution evidence.
5. **Challenge privacy, security, and infrastructure claims.** Pair 2 aggregation did not prove anonymity; Pair 5 hash was unstable; Pair 4 status did not diagnose production. Cite documents and state limits.
