# CI, CD, and release

Jarvis should automate CI, CD, and release as far as the current repository and host allow.

Default CI never uses live paid-provider tests and never needs production secrets.

## Current baseline

The public GitHub remote already exists.

Step 0 starts the pipeline with a secret scan:

- Workflow: [`.github/workflows/secret-scan.yml`](../.github/workflows/secret-scan.yml)
- Command: `bash scripts/check-secrets.sh --tracked`
- Trigger: every push and pull request
- Secrets required: none

GitHub secret scanning and push protection are already enabled on the public repository. See [`security.md`](security.md).

`main` is not yet a protected branch. The public remote currently runs the secret-scan workflow; the `ci` workflow is in this repository and must be on GitHub before it can be required. After that workflow exists on the default branch, require the `checks` and `secret-scan` jobs: lint, types, default tests, coverage, and the secret scan. Step 5 later adds the local-database integration suite to the same default test command.

Step 3 makes the per-commit pipeline:

- Workflow: [`.github/workflows/ci.yml`](../.github/workflows/ci.yml)
- Commands:
  - `bash scripts/check-secrets.sh --tracked`
  - `python -m pip install -e ".[dev]"`
  - `python -m ruff format --check src tests`
  - `python -m ruff check src tests`
  - `python -m mypy src tests`
  - `python -m pytest --cov=jarvis --cov-report=term-missing`
- Coverage fails below 80%. See [`testing.md`](testing.md).
- Secrets required: none
- Live tests: not collected, and `JARVIS_LIVE_TESTS` is unset
- A dedicated [secret-scan workflow](../.github/workflows/secret-scan.yml) still runs the same tracked-file check

CI must call the same commands developers run locally. Keep those commands stable and documented when they appear.

## What grows next

| After step | Check to add |
| --- | --- |
| 5 | Integration tests against disposable PostgreSQL + pgvector, collected by default `pytest` |

## CD and release

No always-on host has been chosen yet. The app also cannot yet run as a long-lived gateway or worker. Until a host exists and the process can stay up:

- keep CI fully automated
- leave CD ready to attach later
- do not put production secrets in the repository
- do not add a deploy workflow that would have nothing durable to run

As soon as a host exists, automate deploy, health checks, and release if the vendor allows it. Do not wait for the hosting milestone to start that work.

Release automation must keep secrets in GitHub or host secret stores. Pull-request CI must not deploy and must not receive production secrets.

Until tagged releases can be produced without secrets or manual copy-paste, use this checklist:

1. Confirm `main` is green on lint, types, default tests, coverage, and secret scan.
2. Confirm the release commit contains no `.env`, credential file, dump, or log.
3. Tag the commit and write notes from the merged changes.
4. Do not publish provider keys or database URLs in the notes.

If a vendor cannot automate one deploy or release step, document the remaining manual action and automate everything else.
