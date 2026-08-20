🇧🇷 [Leia em português](README.pt-BR.md)

# ai-log-triage

CLI that reads an error log (build, CI/CD, or application) and uses the Claude API to auto-triage it: likely cause, severity, suggested fix, and how confident the model is in its own diagnosis.

## Why this project exists

As an IT Infrastructure intern, a good chunk of the work is reading error logs quickly to figure out where to start. This project automates that first pass — it doesn't replace real investigation, but it cuts down the "where do I even begin" time on a large, noisy log.

## How it works

Sends the full log content to Claude with a system prompt that pins down the response format (likely cause / severity / fix / confidence) and asks for honesty: if the log doesn't have enough information, the model is instructed to say so explicitly instead of inventing a confident diagnosis.

## Usage

```bash
export ANTHROPIC_API_KEY="your-key"
pip install anthropic
python3 triage.py path/to/log.txt
```

## Real example (CI log with a database connection failure)

Input log: [`examples/build-failure.log`](./examples/build-failure.log) — a failing test with `psycopg2.OperationalError: connection timed out`.

Real model output:

> ## Likely cause
> The `test_database_connection` test failed because the TCP connection to host `db.internal` (10.0.4.12:5432) hit a 3-second timeout. This indicates the database service (Postgres) isn't reachable from the CI environment — likely the database container/service never came up, isn't on the same network, or there's a firewall/security group blocking traffic between the runner and `db.internal`.
>
> ## Severity
> **High** — the pipeline is blocking merges/deploys (aborted with exit code 1), but the issue is test infrastructure, not application logic, so it doesn't indicate a production bug.
>
> ## Suggested fix
> 1. Check that the database service is defined and healthy in the CI pipeline (health check before the suite runs).
> 2. Confirm DNS/network resolution of `db.internal` from the runner.
> 3. Check the `DATABASE_URL` variable used in the tests.
> 4. Temporarily increase `connect_timeout` just for diagnosis.
> 5. Review the CI orchestrator's logs for the same time window.
>
> ## Confidence
> **Medium** — the connection error is clear, but the log doesn't show whether the database service ever came up.

## Limitations

- Diagnosis quality depends entirely on the log's quality/completeness — a truncated log or one without a stack trace produces a low-confidence diagnosis (that's why the "Confidence" section exists).
- No direct integration with CI systems (GitHub Actions, GitLab CI) yet — today it runs against an already-exported log file.
- API cost per call (no caching or batching of multiple logs).
