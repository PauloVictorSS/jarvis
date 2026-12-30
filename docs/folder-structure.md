# Folder structure

Step 0 created this tree so later steps can fill it. Empty directories keep a `.gitkeep` until they contain real files.

```text
jarvis/
├── PROJECT.md
├── IMPLEMENTATION.md
├── README.md
├── LICENSE
├── pyproject.toml
├── .env.example
├── .gitignore
├── .cursorignore
├── docker-compose.yml          # Step 5
├── alembic.ini                 # Step 5
├── .github/workflows/
├── .cursor/
│   ├── rules/
│   └── skills/
├── docs/
├── migrations/
├── scripts/
├── src/jarvis/
├── clients/phone/
├── tests/
├── logs/
└── var/backups/
```

## Root files

| Path | Role |
| --- | --- |
| `PROJECT.md` | Product foundation. Requirements, architecture ideas, and open choices. |
| `IMPLEMENTATION.md` | Ordered build steps. |
| `README.md` | What Jarvis is and where the other docs live. |
| `LICENSE` | Project license. |
| `.env.example` | Placeholder environment variables only. Safe to commit. |
| `.gitignore` | Keeps secrets, virtualenvs, logs, dumps, coverage, and IDE noise out of git. |
| `.cursorignore` | Keeps the same private files out of Cursor's readable set. Uses gitignore syntax. |
| `pyproject.toml` | Python package metadata, pinned dependencies, and tool config. |
| `docker-compose.yml` | Local PostgreSQL + pgvector. Added in Step 5. |
| `alembic.ini` | Migration config. Added in Step 5. |

`.cursorignore` must stay current. When a new secret or private runtime file appears, block it from Cursor as well as from git. Leave `.env.example`, source, tests, and docs readable.

## Source

| Path | Role |
| --- | --- |
| `src/jarvis/__init__.py` | Package version. |
| `src/jarvis/__main__.py` | `python -m jarvis` entry point. |
| `src/jarvis/app.py` | Composition root. Loads settings and starts the process. |
| `src/jarvis/config.py` | Typed settings from environment variables. |
| `src/jarvis/logging/` | Structured JSON logging, correlation, redaction, and `python -m jarvis.logging`. |
| `src/jarvis/domain/` | Memory items, reminders, conversation turns, internal requests and replies. |
| `src/jarvis/db/` | Engine, sessions, migration helpers. |
| `src/jarvis/memory/` | Persistence of source records, derived memory, history, conversation. |
| `src/jarvis/retrieval/` | Hybrid search, listings, due-item queries. |
| `src/jarvis/time/` | Brazil timezone, relative dates, week and day ranges. |
| `src/jarvis/tools/` | The only side-effect path the agent may call. |
| `src/jarvis/conversation/` | Recent history load and store. |
| `src/jarvis/agent/` | Pydantic AI agent, prompts, capture-policy instructions. |
| `src/jarvis/providers/` | LLM, embedding, STT, and TTS adapters. |
| `src/jarvis/gateway/` | Internal request/reply protocol. Telegram and HTTP adapters. |
| `src/jarvis/worker/` | Background enrichment jobs. |
| `src/jarvis/security/` | Allowlists, redaction helpers, rate limits, phone-client auth. |
| `src/jarvis/backup/` | Periodic memory dumps. |

## Other directories

| Path | Role |
| --- | --- |
| `.github/workflows/` | CI workflows. Every commit runs the secret scan, lint, types, default tests, and coverage. |
| `.cursor/rules/` | Persistent agent rules for imports, tests, logging, docs, tools, and secret hygiene. |
| `.cursor/skills/` | Recurring project workflows. |
| `docs/` | Feature and architecture documentation. |
| `docs/decisions/` | Dated records of choices that `PROJECT.md` left open, including the first coverage threshold. |
| `migrations/` | Alembic revisions. |
| `scripts/` | Local checks and helper scripts, including the secret scan. |
| `clients/phone/` | Dedicated phone client. The client never holds provider keys. |
| `tests/unit/` | Fast unit tests. No paid APIs. Collected by default `pytest`. |
| `tests/integration/` | Local database and multi-module tests. Collected by default `pytest`. |
| `tests/live/` | Opt-in paid-provider smoke tests. Skipped unless `JARVIS_LIVE_TESTS=1`. |
| `tests/fakes/` | Fake clock, ids, store, LLM, embeddings, STT, TTS, and Telegram helpers. |
| `tests/fixtures/` | Portuguese message fixtures and later synthetic payloads. |
| `tests/phone/` | Phone-client tests that do not call paid APIs. |
| `logs/` | Runtime JSON logs. Gitignored and cursorignored except `.gitkeep`. |
| `var/backups/` | Memory dumps. Gitignored and cursorignored except `.gitkeep`. |

## Secrets and private runtime files

Real secrets live in a local `.env` or a host secret store. They do not belong in this tree as tracked files.

Do not commit, and do not leave Cursor-readable:

- `.env` and other local secret files
- credential JSON, private keys, and service-account files
- backup dumps
- local logs that may contain operational or personal data
