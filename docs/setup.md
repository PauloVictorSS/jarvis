# Setup

Jarvis is a Python 3.12+ project. These commands are the stable local entry points. Later CI must call the same commands.

## Prerequisites

- Python 3.12 or newer
- Git
- A local `.env` copied from [`.env.example`](../.env.example)

Copy the example file and replace every placeholder with a real local value. Never commit `.env`.

```bash
cp .env.example .env
```

On Windows, the same copy can be done from Git Bash or by duplicating the file in the editor.

Install the local secret-scan hook once per clone:

```bash
bash scripts/install-git-hooks.sh
```

## Install

From the repository root:

```bash
python -m venv .venv
```

Activate the virtualenv (`.venv\Scripts\activate` on Windows, `source .venv/bin/activate` on Unix), then install the package with development tools:

```bash
python -m pip install -e ".[dev]"
```

## Run

```bash
python -m jarvis
```

The process loads configuration, writes structured JSON logs to stdout and `logs/jarvis.jsonl`, and reports that Jarvis is not fully implemented yet. It does not print tokens, database passwords, or other secret values.

If a required setting is missing or still a placeholder, startup fails with the field names only.

Inspect logs with:

```bash
python -m jarvis.logging --list-requests
python -m jarvis.logging --request-id REQUEST_ID
```

See [`logging.md`](logging.md) for the event catalog, request summaries, and the other CLI filters.

## Developer commands

| Task | Command |
| --- | --- |
| Install | `python -m pip install -e ".[dev]"` |
| Format check | `python -m ruff format --check src tests` |
| Lint | `python -m ruff check src tests` |
| Type check | `python -m mypy src tests` |
| Default tests | `python -m pytest` |
| Default tests and coverage | `python -m pytest --cov=jarvis --cov-report=term-missing` |
| Unit tests | `python -m pytest tests/unit` |
| Integration tests | `python -m pytest tests/integration` |
| Live tests | `JARVIS_LIVE_TESTS=1 python -m pytest tests/live` |
| Inspect logs | `python -m jarvis.logging --list-requests` |
| Recover one request | `python -m jarvis.logging --request-id REQUEST_ID` |

Default `pytest` runs unit tests and, later, local integration tests. It does not collect live tests. Integration tests are reserved for later database work. Until those tests exist, the integration command collects nothing.

Default tests must not call paid APIs. Live tests stay behind `JARVIS_LIVE_TESTS=1` and are not part of the default command. See [`testing.md`](testing.md).

## Configuration

Settings come from environment variables and, for local development, from `.env`. See [`configuration.md`](configuration.md).
