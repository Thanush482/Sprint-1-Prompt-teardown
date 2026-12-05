# Pair 4 — Nginx HTTP 413 Upload Tests

This folder contains synthetic upload files and Nginx configurations used to investigate HTTP 413 request-body limits.

## Contents

- `nginx/flawed.conf` — original 1 MB request-body limit.
- `nginx/corrected.conf` — revised 10 MB request-body limit.
- `uploads/small_500kb.pdf` — synthetic 500 KB upload.
- `uploads/large_3_4mb.pdf` — synthetic 3.4 MB upload.
- `uploads/small.pdf` and `uploads/large.pdf` — additional synthetic test files.

## Test scope

The experiments compare front-proxy and mock-upstream request-body limits using local Docker containers and curl.

HTTP 200 indicates acceptance by the tested Nginx path. It does not prove PDF validity or permanent storage. The mock upstream is not the production application.

See `../evidence/pair4/` for the recorded configurations, commands, observations, and test results.
