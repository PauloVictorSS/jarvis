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

`main` is not yet a protected branch. Required status checks should be attached as soon as this workflow exists on GitHub, without waiting for hosting. The first required check is the secret scan. Later required checks are lint, types, unit tests, coverage, and the local-database integration suite.

Step 1 adds the installable package and the first code checks:

- Workflow: [`.github/workflows/ci.yml`](../.github/workflows/ci.yml)
- Commands:
  - `python -m pip install -e ".[dev]"`
  - `python -m ruff format --check src tests`
  - `python -m ruff check src tests`
  - `python -m mypy src tests`
  - `python -m pytest tests/unit`
- Secrets required: none

## What grows next

Per-commit checks grow as later steps add more commands:

| After step | Check to add |
| --- | --- |
| 3 | Coverage threshold, live-test gate, and the same secret scan in the main CI workflow |
| 5 | Integration tests against disposable PostgreSQL + pgvector |

CI must call the same commands developers run locally. Keep those commands stable and documented when they appear.

## CD and release

No always-on host has been chosen yet. Until a host exists:

- keep CI fully automated
- leave CD ready to attach later
- do not put production secrets in the repository

As soon as a host exists, automate deploy, health checks, and release if the vendor allows it. Do not wait for the hosting milestone to start that work.

Release automation must keep secrets in GitHub or host secret stores. Pull-request CI must not deploy and must not receive production secrets.

If a vendor cannot automate one deploy or release step, document the remaining manual action and automate everything else.
