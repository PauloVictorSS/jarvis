# Jarvis — Implementation Steps

This document is the implementation plan for Jarvis. It turns the product intent and architecture ideas in [`PROJECT.md`](PROJECT.md) into ordered build steps.

A step is not a commit. Each step can contain many files, many changes, several working sessions, and several commits. Public-repository hygiene therefore starts in Step 0 and stays in force for every later commit. The project is considered complete only when every step is finished, including tests, logging, documentation, always-on hosting, and the dedicated phone client.

Where useful, a step still leaves something that can be exercised locally. That is a convenience, not a requirement that every step be a finished product.

`PROJECT.md` remains the product foundation. This file does not replace it. If a later decision changes an open item from section 7 or 9 of `PROJECT.md`, record the choice in `docs/decisions/` and update this plan only if the step sequence itself changes.

---

## How to use this document

1. Work through the steps in order unless a later step is clearly independent.
2. Do not start provider or Telegram work before the local domain, memory, tools, and test fakes exist. Host choice and CD can start earlier if a host already exists, but the done-state runtime still waits until the backend can actually run there.
3. Keep `PROJECT.md` as the source of product requirements. If a step needs a schema field, a tool name, or a queue choice that `PROJECT.md` left open, pick a simple default, document it, and move on.
4. Every step that adds a feature must also update the relevant docs, tests, and log events for that feature.
5. Do not treat comments as documentation. Comments are fine for a non-obvious local constraint. Feature and architecture explanation belongs in `docs/`.
6. Expect commits throughout the steps. Before every commit, keep secrets, dumps, logs, and private runtime files out of git and out of Cursor's readable set.
7. Automate CI, CD, and release as far as the current repo and host allow. Checks on every commit start as soon as there is something to check. Deploy automation starts as soon as a host exists, even if that happens before Step 22.
8. Finish the Telegram backend and always-on host before building the dedicated phone client. The phone client reuses that backend.

---

## Cross-cutting rules

These rules apply to every step after Step 0.

### Python and imports

- The backend is Python.
- Put every import at module top level.
- Do not import inside functions, methods, or nested scopes.
- If a circular import appears, split the modules. Do not hide the cycle with a lazy import.
- Prefer explicit package imports from `jarvis...`.
- Keep one composition root that wires real implementations. Domain code should depend on small interfaces, not on Telegram, Groq, or Google SDKs.
- The dedicated phone client may use another language after Step 24. Python import rules still apply to every Python module in the backend and in any Python tooling.

### Tests

Jarvis needs a large unit-test suite and automated tests, with good coverage of domain behavior.

Default automated tests must be safe and cheap:

- Unit tests never call paid or metered APIs.
- Unit tests never need Telegram, Groq, Google Cloud, OpenAI, Anthropic, Voyage, Cartesia, or a live Supabase project.
- Provider SDKs are tested through fakes, fixtures, and contract tests against recorded or synthetic payloads.
- Database tests may use local PostgreSQL + pgvector. They must not depend on a paid hosted project.
- A function that can generate cost — LLM calls, embeddings, STT, TTS, Telegram send, hosted database writes from CI — is either mocked in the default suite, or marked as a live test.

Live tests are allowed only as an explicit, opt-in suite:

- Marker: `live`
- Gate: an environment flag such as `JARVIS_LIVE_TESTS=1`
- Never run live tests in the default local command or in ordinary CI
- Keep live tests few, documented, and budget-aware
- Prefer one smoke check per paid provider over a large live matrix

Coverage expectations:

- Domain logic, tools, retrieval filters, date resolution, capture policy, delete confirmation, logging redaction, and configuration should have strong unit coverage.
- Adapters should have contract tests with fakes.
- Overall coverage should be high. Exact percentages can be set in Step 3 and raised later. Do not chase coverage by asserting trivial getters while leaving capture, retrieval, or delete confirmation untested.

### Logging and debugging

Jarvis needs structured logs that a person can follow after the fact.

- Use structured logs, preferably JSON, with a stable event name, timestamp, level, and correlation ids.
- Correlate a user turn with one `request_id` from gateway intake through agent, tools, storage, worker, STT, and TTS.
- Log the start and end of important operations, including duration and outcome.
- Keep personal memory, raw notes, full transcripts, and secrets out of logs. Redact or hash content. Log identifiers, lengths, categories, and error classes.
- Do not log API keys, bot tokens, database URLs, or authorization headers.
- Provide a simple way to inspect logs later: JSON lines on disk plus a small CLI that filters by time, level, event, component, and `request_id`.
- Document the log event catalog in `docs/logging.md`.

### Documentation

Write documents that explain features and architecture. Do not rely on code comments for that job.

Minimum documentation set, grown across the steps:

| File | Purpose |
| --- | --- |
| `README.md` | What Jarvis is, how to run it locally, where the other docs live |
| `docs/architecture.md` | Components, fast path, background path, request flow |
| `docs/folder-structure.md` | What lives in each directory and why |
| `docs/setup.md` | Local install, env vars, Docker, first run |
| `docs/configuration.md` | Settings, secrets, defaults, timezone, models |
| `docs/logging.md` | Event catalog, correlation, redaction, how to debug |
| `docs/testing.md` | Suites, markers, fakes, live-test gates, coverage |
| `docs/memory.md` | Memory model, source vs derived records, validity |
| `docs/retrieval.md` | Hybrid search, listings, time filters |
| `docs/tools.md` | Tool surface, side effects, confirmation rules |
| `docs/agent.md` | Agent role, conversation, capture policy |
| `docs/voice.md` | STT, TTS, audio conversion, spoken-reply policy |
| `docs/telegram.md` | Gateway, owner allowlist, message mapping |
| `docs/worker.md` | Background jobs, retries, enrichment |
| `docs/security.md` | Access, secrets, public repo, Telegram, phone client |
| `docs/operations.md` | Backups, health, logs, process lifecycle |
| `docs/ci-cd.md` | Checks on every commit, automated tests, deploy, and release |
| `docs/deployment.md` | Always-on host, done-state runtime |
| `docs/phone-client.md` | Dedicated phone client: open, talk, listen, auth, Android constraints |
| `docs/decisions/` | Dated records of open choices after they are made |

`docs/README.md` should index these files.

### Security, public repository, and cost

- Secrets stay in environment variables or a secret store. They never enter git.
- The codebase is public from the first commit that leaves the machine. Access control, redaction, and least privilege start in Step 0, not after the Telegram loop exists.
- Every commit must be safe to publish: no `.env`, tokens, database URLs, backup dumps, raw logs, or personal memory.
- `.gitignore` and `.cursorignore` stay current as new secret or private runtime files appear.
- If a secret is committed, rotate it. Do not rely on deleting the file in a later commit.
- Personal use should stay inexpensive. Default tests must not burn API credits.
- Spoken replies stay short. Long lists can be summarized in audio and shown in text.

### CI, CD, and release

- Automate CI, CD, and release as much as possible.
- Every commit and pull request should run the automated checks that already exist: lint, types, tests, coverage, and secret scan.
- Default CI never uses live paid-provider tests and never needs production secrets.
- The host vendor may be chosen before Step 22. The exact purchase date is unknown. As soon as a host exists, check whether deploy, health checks, and release can be automated, and do that work then rather than waiting for the hosting milestone.
- If no host exists yet, keep CI fully automated and leave CD ready to attach later.
- Release automation must keep secrets in GitHub or host secret stores, never in the repository.

### Completion

The Telegram loop on an always-on host is a major milestone. The project is done only after that milestone and after the dedicated phone client can open in one or two taps and hold a multi-turn conversation, with voice as the default reply, memory stored in Supabase PostgreSQL + pgvector, and the development computer off.

---

## Target folder structure

Step 0 creates this tree. Later steps fill it. Empty directories keep a `.gitkeep` until they contain real files.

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
├── docker-compose.yml
├── alembic.ini
├── .github/
│   └── workflows/
├── .cursor/
│   ├── rules/
│   └── skills/
├── docs/
│   ├── README.md
│   ├── decisions/
│   └── ...
├── migrations/
├── scripts/
├── src/
│   └── jarvis/
│       ├── __init__.py
│       ├── __main__.py
│       ├── app.py
│       ├── config.py
│       ├── logging/
│       ├── domain/
│       ├── db/
│       ├── memory/
│       ├── retrieval/
│       ├── time/
│       ├── tools/
│       ├── conversation/
│       ├── agent/
│       ├── providers/
│       │   ├── llm/
│       │   ├── embeddings/
│       │   ├── stt/
│       │   └── tts/
│       ├── gateway/
│       │   ├── protocol.py
│       │   ├── telegram/
│       │   └── http/
│       ├── worker/
│       ├── security/
│       └── backup/
├── clients/
│   └── phone/
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── live/
│   ├── fakes/
│   ├── fixtures/
│   └── phone/
├── logs/
└── var/
    └── backups/
```

`logs/` and `var/` are runtime directories. They are gitignored except for `.gitkeep` if a placeholder is useful.

Suggested module responsibilities:

| Path | Role |
| --- | --- |
| `src/jarvis/app.py` | Composition root. Builds config, logging, stores, providers, agent, gateway, worker. |
| `src/jarvis/config.py` | Typed settings from environment variables. |
| `src/jarvis/logging/` | Structured logging, correlation, redaction, log inspection CLI. |
| `src/jarvis/domain/` | Memory items, reminders, conversation turns, internal requests and replies. |
| `src/jarvis/db/` | Engine, sessions, migrations helpers. |
| `src/jarvis/memory/` | Persistence of source records, derived memory, history, conversation. |
| `src/jarvis/retrieval/` | Hybrid search, listings, due-item queries. |
| `src/jarvis/time/` | Brazil timezone, relative dates, week and day ranges. |
| `src/jarvis/tools/` | The only side-effect path the agent is allowed to call. |
| `src/jarvis/conversation/` | Recent history load and store. |
| `src/jarvis/agent/` | Pydantic AI agent, prompts, capture-policy instructions. |
| `src/jarvis/providers/` | LLM, embedding, STT, and TTS adapters behind small interfaces. |
| `src/jarvis/gateway/` | Internal request/reply protocol. Telegram is one adapter. HTTP is the phone-client adapter. |
| `src/jarvis/worker/` | Background enrichment jobs. |
| `src/jarvis/security/` | Allowlists, redaction helpers, rate limits, phone-client auth. |
| `src/jarvis/backup/` | Periodic memory dumps. |
| `clients/phone/` | Dedicated phone client. Filled after the research step. The client never holds provider keys. |
| `tests/fakes/` | Fake LLM, embeddings, STT, TTS, clock, Telegram, and store helpers. |
| `tests/live/` | Opt-in paid-provider smoke tests. |
| `tests/phone/` | Phone-client unit, UI, and contract tests that do not call paid APIs. |

---

## Recommended defaults for open choices

`PROJECT.md` leaves some implementation choices open. The steps below use these defaults unless a later listening test or measurement overturns them. Record the final choice in `docs/decisions/`.

| Open item | Default for the first build |
| --- | --- |
| Queue | PostgreSQL-backed job table. Redis is optional later. |
| Local test database | Docker Compose PostgreSQL + pgvector. Supabase is the real hosted store. |
| Telegram intake | Long polling in development. Webhook can come with always-on hosting. |
| Package layout | `src/jarvis` with pytest, Ruff, and a type checker. |
| Settings | `pydantic-settings`, `.env` for local development, `.env.example` in git. |
| Migrations | Alembic, with pgvector enabled in the first migration. |
| Audio conversion | `ffmpeg` for OGG/Opus and Telegram voice formats. |
| Conversation model | Unlocked until Step 20. The agent is model-agnostic from the start. |
| Embedding model | Unlocked until Step 20. Stored vectors are tied to the chosen model and dimension. |
| Google voice | Unlocked until listening tests in Step 20. |
| Host vendor | Unlocked until chosen. Step 22 is the latest done-state hosting step, but the host may be chosen earlier. As soon as it exists, automate deploy and release if the vendor allows it. Local computer is development only. |
| Phone client stack | Unlocked until the research in Step 24. Candidates include PWA, native Android, and a thin hybrid. The choice must support one-or-two-tap open and multi-turn voice without Telegram's per-message buttons. |

---

## Step 0 — Repository skeleton, Cursor rules, and public-repository baseline

**Goal.** Turn the current two-file repo into a navigable project shell that later steps can fill, and make every future commit safe for a public GitHub repository.

**Depends on.** Nothing.

**Main work**

- Create the folder tree above, with `.gitkeep` in empty directories that should exist from the start.
- Add `.gitignore` for Python, virtualenvs, `.env`, logs, local databases, backup dumps, coverage output, and IDE noise.
- Add `.cursorignore` so Cursor cannot read secrets or private runtime data. Include at least the real `.env` and other local secret files, while leaving `.env.example` readable. Also ignore credential files, private keys, service-account JSON, backup dumps, and local logs that may contain operational or personal data. Use `.gitignore` syntax, and keep `.env.example`, source, tests, and docs accessible.
- Add `.env.example` with placeholders only: bot token, owner Telegram user id, database URL, provider keys, model names, timezone, log level, live-test flag.
- Add a short `README.md` that points to `PROJECT.md`, this file, and `docs/`.
- Add `docs/README.md` and `docs/folder-structure.md`.
- Start `docs/security.md` now, not in a later hardening step. Record the public-repo rules: secrets never enter git, `.env.example` is placeholders only, dumps and logs stay private, and a leaked key is rotated.
- Create Cursor project rules under `.cursor/rules/` for:
  - module-level imports only
  - test cost isolation and live-test gates
  - structured logging and personal-data redaction
  - documentation of features and architecture in `docs/`
  - tool side effects, delete confirmation, and public-repo secret hygiene on every commit
- Create project skills under `.cursor/skills/` for recurring work, for example implementing a step, adding a provider adapter, adding a tool, and adding a documented feature.
- Add a `docs/decisions/0000-template.md` so later open choices have a place to land.
- Keep `PROJECT.md` and `LICENSE` unchanged except for links from the README if needed.
- Mention `.cursorignore` in `docs/folder-structure.md` and in the secret-hygiene Cursor rule, so later steps keep new secret files blocked from Cursor as well as from git.
- Add a pre-commit or equivalent local check that refuses to commit `.env`, credential files, dumps, or obvious secrets. Later CI must run the same class of check.
- Document that GitHub secret scanning should be enabled as soon as the public remote exists, and that any key found in git history is rotated.
- Treat this step as the first public-repository hardening. Later steps add runtime controls; they do not postpone secret hygiene.
- Create `.github/workflows/` and start `docs/ci-cd.md`. Record the intent to automate CI, CD, and release as far as possible, and that per-commit checks will grow as soon as Step 1 and Step 3 add commands and tests.
- If a public GitHub remote already exists, enable secret scanning and plan required status checks for later CI. Do not wait for the hosting step to protect `main`.

**Docs**

- `README.md`
- `docs/README.md`
- `docs/folder-structure.md`
- `docs/security.md`
- `docs/ci-cd.md`

**Tests and logging**

- None yet, beyond making sure ignored paths cannot be committed and that Cursor cannot read the real `.env` or the other blocked secret paths.

**Checkpoint**

- The repo shows the intended structure.
- Cursor rules and skills are present.
- `.cursorignore` is present and blocks the real `.env` plus the other secret and private runtime files.
- A first commit can be made without publishing secrets.
- A new contributor can tell where code, tests, docs, and secrets belong.

---

## Step 1 — Python package, developer commands, and configuration

**Goal.** Make Jarvis an installable Python project with typed configuration and a single way to run development commands.

**Depends on.** Step 0.

**Main work**

- Add `pyproject.toml` with package metadata, runtime dependencies, and dev dependencies.
- Choose and pin the first dependency set: Pydantic, pydantic-settings, pytest, coverage, Ruff, a type checker, and the database stack that later steps will use.
- Create `src/jarvis/` with `__init__.py`, `__main__.py`, `app.py`, and `config.py`.
- Load settings from environment variables: timezone default `America/Sao_Paulo`, language `pt`, log level, database URL placeholders, model names, owner Telegram user id.
- Fail fast on missing required settings, with a clear error that does not print secret values.
- Add developer commands for install, format/lint, type check, unit tests, and later integration tests. CI must later call these same commands, so keep them stable and documented.
- Add `docs/setup.md` and `docs/configuration.md`.
- Update `README.md` with local setup.
- Keep configuration examples free of real secrets. Any committed config file must be safe for the public repository.
- If a host has already been chosen, note the vendor in `docs/decisions/` and check whether that host can receive automated deploys later. Do not block this step on hosting.

**Docs**

- `docs/setup.md`
- `docs/configuration.md`
- update `README.md`

**Tests**

- Unit tests for settings defaults, required fields, timezone default, and secret-safe error messages.
- No network.

**Checkpoint**

- `python -m jarvis` or an equivalent command can start far enough to load config and report that the system is not fully implemented yet.
- Lint and the empty-or-small unit suite run.

---

## Step 2 — Structured logging, correlation, redaction, and log inspection

**Goal.** Give the rest of the system one logging approach that is easy to follow when something goes wrong.

**Depends on.** Step 1.

**Main work**

- Implement `src/jarvis/logging/` with structured JSON logging to stdout and to a rotating file under `logs/`.
- Define correlation context: `request_id`, `conversation_id`, `turn_id`, `component`, `event`.
- Add helpers to bind context for the duration of a request or job, without importing inside functions.
- Define a first event catalog: process start, config loaded, request received, request finished, error, redaction applied.
- Implement redaction for secrets and for user/memory content. Default logs store identifiers, lengths, and categories, not note text or transcripts.
- Add a small CLI, for example `python -m jarvis.logging`, that filters log files by time, level, event, component, and `request_id`.
- Wire logging into process startup in `app.py`.
- Write `docs/logging.md`, including how to debug a failed turn from one `request_id`.

**Docs**

- `docs/logging.md`
- update `docs/setup.md`

**Tests**

- Unit tests for JSON shape, correlation fields, redaction of secrets, redaction of user content, and CLI filters.
- Confirm that a known secret value never appears in captured log output.

**Checkpoint**

- Starting the process writes readable structured logs.
- The CLI can recover one request from a log file.

---

## Step 3 — Test foundation, fakes, coverage, cost isolation, and per-commit CI

**Goal.** Establish the automated test system before feature code grows around it, and run those checks on every commit.

**Depends on.** Steps 1 and 2.

**Main work**

- Organize `tests/unit`, `tests/integration`, `tests/live`, `tests/fakes`, and `tests/fixtures`. Leave `tests/phone/` ready for the later client steps.
- Configure pytest markers: `unit`, `integration`, `live`.
- Make the default command run unit tests only, or unit plus local integration tests, and never live tests.
- Add coverage configuration and a first threshold that can be raised later.
- Create fake building blocks: clock, id generator, in-memory or stub store, fake LLM, fake embeddings, fake STT, fake TTS, fake Telegram transport.
- Add fixtures for Portuguese messages used throughout the product: ordinary talk, clear capture, ambiguous capture, due-item questions, category listing, corrections, delete confirmation.
- Write `docs/testing.md` with the cost rule: default tests must not call paid APIs; live tests are opt-in and documented.
- Add a CI workflow that runs on every commit and pull request: lint, type check, unit tests, coverage, and a secret scan. CI must not have live-test credentials, and it must fail if a secret-like file is tracked.
- Make the default branch require those checks once the public remote exists.
- Document how a developer may run a live smoke test later, and what it can cost.
- Update `docs/ci-cd.md` with the per-commit pipeline. If a host has already been chosen by this point, check whether a first deploy workflow is already possible. If the app cannot yet run on that host, record the gap and keep CI automated.
- Automate release notes or tagged releases only if that can be done without secrets or manual copy-paste. Otherwise leave a documented release checklist and automate it later.

**Docs**

- `docs/testing.md`
- update `docs/ci-cd.md`
- update `README.md`

**Tests**

- Tests for the fakes themselves where they contain behavior, for marker configuration, and for the live-test gate refusing to run without the flag.
- CI green on the skeleton suite.

**Checkpoint**

- `pytest` is the default automated path.
- A live test cannot run accidentally.
- Every commit runs lint, types, unit tests, coverage, and secret scan.

---

## Step 4 — Domain model, internal protocol, and architecture docs

**Goal.** Name the core objects of Jarvis before database tables and Telegram details lock the design.

**Depends on.** Steps 1–3.

**Main work**

- Define domain types for memory items, memory types, source records, derived memory, reminders, conversation turns, internal inbound requests, and outbound replies.
- Keep source text distinct from derived tags, summaries, embeddings, and extracted facts.
- Define validity: active, superseded, deactivated. Deactivation is not deletion.
- Define the internal gateway protocol: user identity, text or audio payload, timestamp, reply preferences. Telegram will map into this later.
- Define reply preferences with voice as the default and text as support.
- Write `docs/architecture.md` and `docs/memory.md`.
- Update `docs/folder-structure.md` if module boundaries become clearer.

**Docs**

- `docs/architecture.md`
- `docs/memory.md`
- update `docs/folder-structure.md`

**Tests**

- Unit tests for domain validation: required source text, memory types, reminder due timestamps, delete-confirmation state, reply defaults.
- Serialization tests for the internal request and reply types.

**Checkpoint**

- The domain language of the system exists in code and docs, even if nothing is persisted yet.

---

## Step 5 — Local database, schema, and migrations

**Goal.** Create the durable memory store shape: PostgreSQL + pgvector, usable locally and later on Supabase.

**Depends on.** Step 4.

**Main work**

- Add Docker Compose for local PostgreSQL with pgvector.
- Add Alembic and the first migrations.
- Enable `vector` and, if needed, full-text search helpers.
- Design tables for source memory, derived memory, conversation history, pending delete confirmations, and background jobs. Exact names can be chosen here and documented.
- Include fields that match the product: original text, type or category, created at, occurred at, event date, reminder due at, active or superseded state, tags, metadata, embedding, and a link to the originating conversation turn.
- Prefer the schema to support later listings, time filters, and history, without requiring a perfect final model on day one.
- Add database session helpers in `src/jarvis/db/`.
- Document how local Postgres relates to Supabase Free, including the later need for `sa-east-1` and the lack of automatic backups on Free.
- Keep the Supabase service-role key server-side only.

**Docs**

- update `docs/memory.md`
- update `docs/setup.md`
- update `docs/configuration.md`
- start `docs/operations.md` with local database notes

**Tests**

- Integration tests that apply migrations to a fresh local database and confirm required extensions and tables exist.
- These tests use local Docker Postgres. They do not call Supabase.
- Extend CI so every commit also runs these integration tests against a disposable Postgres + pgvector service. Still no Supabase and no paid APIs.

**Checkpoint**

- A developer can start Postgres, migrate, and inspect the schema.
- CI applies migrations on every commit.

---

## Step 6 — Memory store: write, read, update, deactivate, and history

**Goal.** Persist and retrieve memory records through a store interface, without the agent yet.

**Depends on.** Step 5.

**Main work**

- Implement the memory store in `src/jarvis/memory/`.
- Support create, get by id, update fields, deactivate, list by category, list by time range, and recover superseded history.
- Keep the original user content on every write.
- On fact correction, mark the older record inactive or superseded and link it to the new one. Do not silently destroy history.
- Store conversation-turn linkage when a record is created from a turn.
- Implement permanent delete as a separate store operation. The confirmation gate is enforced in the tool layer in a later step, but the store should still treat delete as explicit and irreversible.
- Log store operations with record ids, types, and outcomes. Do not log note bodies.
- Keep the store behind an interface so unit tests can use a fake store and integration tests can use local Postgres.

**Docs**

- update `docs/memory.md`

**Tests**

- Unit tests against the fake store for create, update, deactivate, supersede, history, and delete.
- Integration tests against local Postgres for the same behaviors, including listing and history.

**Checkpoint**

- Memory records can be written and read from a small script or test, independently of Telegram and the LLM.

---

## Step 7 — Retrieval: hybrid search, filters, and complete listings

**Goal.** Answer the product’s retrieval questions with more than one lookup method.

**Depends on.** Step 6.

**Main work**

- Implement `src/jarvis/retrieval/`.
- Support semantic search over embeddings, keyword or full-text search, SQL filters, and combinations of those signals.
- Support deterministic category listing, such as all recipes, without relying on top-K semantic results.
- Support time-range queries for “what happened last week?”.
- Prefer active facts when the question is about current truth, while still allowing history queries.
- Add a retrieval result type that tools and the agent can consume.
- Until a real embedding provider exists, accept precomputed vectors in tests and allow keyword/filter retrieval to work without embeddings.
- Document the mapping from question type to retrieval method in `docs/retrieval.md`.

**Docs**

- `docs/retrieval.md`
- update `docs/memory.md`

**Tests**

- Unit tests for ranking merge, active-fact preference, category listing, and time filters, using fixtures.
- Integration tests that insert a small Portuguese corpus and retrieve by keyword, category, date, and, when embeddings are present, meaning.
- No paid embedding API in the default suite.

**Checkpoint**

- Fixture notes can be found by meaning-ready hooks, by words, by category, and by period.

---

## Step 8 — Time, reminders, and due-item lookup

**Goal.** Resolve spoken dates in Brazil time and retrieve what is due when the user asks.

**Depends on.** Steps 6 and 7.

**Main work**

- Implement `src/jarvis/time/` with `America/Sao_Paulo` as the default timezone.
- Resolve relative expressions needed by the product: today, tomorrow, next week, Friday, a specific date and hour.
- Keep resolution deterministic and testable by injecting a clock.
- Store reminders with a due timestamp. Do not add proactive push, cron delivery, or Google Calendar.
- Implement due-item queries for a day, a week, and a specific date, covering both reminders and events.
- Support later changes at the store/tool boundary: reschedule, cancel, mark done.
- Document reminder behavior: stored items, retrieved on request.

**Docs**

- update `docs/memory.md`
- update `docs/retrieval.md`
- add a time/reminder section, either in `docs/memory.md` or a dedicated `docs/reminders.md`

**Tests**

- Unit tests for relative-date resolution around midnight, week boundaries, and daylight-saving behavior if relevant.
- Unit tests for “this week”, “tomorrow”, and “Friday” against a frozen clock.
- Integration tests for due-item lookup over local Postgres.

**Checkpoint**

- A reminder saved as “amanhã às 9” can be stored with a Brazil-time due timestamp and listed later by asking for tomorrow or this week.

---

## Step 9 — Tool layer and side-effect rules

**Goal.** Give the future agent a small, validated tool surface. Tools own side effects. The model proposes; tools decide whether a write is legal.

**Depends on.** Steps 6–8.

**Main work**

- Implement `src/jarvis/tools/` with capabilities, not necessarily the original note names:
  - save memory
  - create reminder
  - search memory
  - list by category or period
  - update or deactivate
  - permanently delete, only after explicit confirmation
  - enqueue follow-up work, once the job table exists; a no-op or stub enqueue is acceptable until Step 13
- Validate dates, required fields, and owner identity inside tools.
- For delete: first call creates a pending confirmation; a later explicit confirmation performs the delete. Saving, updating, and deactivating do not require that gate.
- Keep tool errors typed and loggable.
- Write `docs/tools.md`.
- Tools must not call Telegram, STT, or TTS.

**Docs**

- `docs/tools.md`

**Tests**

- Unit tests for every tool against the fake store and frozen clock.
- Tests that delete without confirmation does not remove the record.
- Tests that invalid dates are rejected rather than guessed into the database.
- Integration tests for the same tools against local Postgres.

**Checkpoint**

- The tool layer can be driven from tests as if an agent had called it.

---

## Step 10 — Conversation history and turn context

**Goal.** Keep recent conversation so follow-ups, pronouns, and corrections work.

**Depends on.** Steps 4, 6, and 9.

**Main work**

- Implement `src/jarvis/conversation/` to store and load recent turns for the owner.
- Persist enough history for “isso”, “o mesmo de ontem”, and “não, era o filtro do ar”.
- Define how much history is loaded by default. Keep the first version simple and documented.
- Link memory writes to the turn that created them.
- Make history available to the agent as structured messages, not as an afterthought dump.
- Log turn ids and history length, not the full transcript.

**Docs**

- update `docs/architecture.md`
- add conversation notes to `docs/agent.md` or a short `docs/conversation.md`

**Tests**

- Unit tests for append, load, truncation, and turn linkage.
- Integration tests for conversation persistence in local Postgres.

**Checkpoint**

- A sequence of turns can be stored and reloaded for the next agent call.

---

## Step 11 — Agent, conversation policy, and text-only local loop

**Goal.** Stand up the Pydantic AI agent so Jarvis can talk, decide, and call tools without Telegram or voice.

**Depends on.** Steps 9 and 10.

**Main work**

- Implement `src/jarvis/agent/` with Pydantic AI.
- Keep the conversation model configurable. Do not hardcode a vendor into agent logic.
- Write the system instructions in line with the product:
  - Portuguese replies
  - natural conversation
  - tools only when needed
  - ordinary talk is not stored
  - clear important unsolicited facts are saved
  - unclear capture gets “quer que eu anote?”
  - spoken-style brevity, even before TTS exists
  - no database language in user-facing replies
- Pass recent history on every turn.
- Resolve follow-ups from history before searching memory.
- Use the fake LLM in default tests. A real model is a live concern.
- Provide a local text loop, for example a CLI conversation, so the agent can be exercised before Telegram.
- Write `docs/agent.md`.

**Docs**

- `docs/agent.md`
- update `docs/architecture.md`

**Tests**

- Unit tests with a scripted fake model for:
  - greeting with no tool call
  - clear capture
  - ambiguous capture asking for confirmation
  - retrieval question
  - due-item question
  - correction in context
  - delete confirmation flow
- Tests that the agent cannot bypass tools to write memory.

**Cost note**

- Do not put live model calls in the default suite.
- Manual local conversation against a real model is allowed for development, with the understanding that it costs tokens.

**Checkpoint**

- A local text conversation can save a note, ignore ordinary talk, search memory, and ask before an unclear write, using a fake model in tests and optionally a real model by hand.

---

## Step 12 — Fast-path writes and immediate confirmation

**Goal.** Make capture feel immediate. Persist the source record quickly, confirm, and leave enrichment for later.

**Depends on.** Step 11.

**Main work**

- Split write behavior into fast persist and later enrichment.
- On a confirmed save, store the source record and return a user-facing confirmation without waiting for embeddings, tags, or conflict checks.
- Keep reminder creation on the fast path, because the due time must be stored before the confirmation is trustworthy.
- Keep search and due-item lookup on the fast path.
- Ordinary conversation with no memory action skips storage work.
- Log fast-path duration separately from later background duration.
- Document the rule: if the user needs the result to hear a correct answer, the work stays on the fast path; if the user only needs a confirmation, heavy work can wait.

**Docs**

- update `docs/architecture.md`
- update `docs/agent.md`
- update `docs/tools.md`

**Tests**

- Tests that a save confirmation does not require an embedding to exist yet.
- Tests that reminder confirmation includes a stored due time.
- Tests that a search answer does wait for retrieval.

**Checkpoint**

- A save can be confirmed while derived fields are still empty.

---

## Step 13 — Background worker, embeddings interface, enrichment, and fact updates

**Goal.** Finish the cold path: embeddings, metadata, and conflict handling outside the reply loop.

**Depends on.** Step 12.

**Main work**

- Implement a PostgreSQL-backed job table and `src/jarvis/worker/`.
- Enqueue enrichment after a fast-path write.
- Implement the embedding provider interface in `src/jarvis/providers/embeddings/`, plus a fake for tests. The real model stays unlocked until Step 20.
- Generate embeddings, extract tags or structured metadata, and refine category when useful.
- Detect whether a new fact updates an older one and supersede the old fact when that is the right action.
- Add retries, failure state, and logging for jobs.
- A failed enrichment must not delete or hide the source record.
- The worker can run in-process for early local use if that is simpler, but the job records and retry semantics should still exist. Prefer a clear worker entrypoint even if both processes share a machine.
- Write `docs/worker.md`.

**Docs**

- `docs/worker.md`
- update `docs/architecture.md`
- update `docs/memory.md`

**Tests**

- Unit tests for enqueue, retry, failure, and supersede decisions using fakes.
- Integration tests that a saved note later receives an embedding from the fake embedder and becomes semantically searchable.
- No paid embedding calls in the default suite.

**Checkpoint**

- After a save, a worker pass can enrich the record. Search by meaning becomes possible on local data.

---

## Step 14 — Telegram gateway and owner-only text loop

**Goal.** Put Jarvis on the phone as a text bot, still without requiring voice.

**Depends on.** Steps 2, 11, and 13.

**Main work**

- Implement `src/jarvis/gateway/telegram/`.
- Map Telegram updates into the internal request protocol and map replies back to Telegram.
- Accept only the owner’s numeric Telegram user id. Ignore every other account. Usernames are not the allowlist.
- Support text messages first.
- Keep the gateway thin. It does not own memory, tools, or prompts.
- Use long polling for local development unless a webhook is already convenient.
- Add rate limiting even for one user.
- Log intake, ignore-events for unknown users, and reply send outcomes, without storing message bodies.
- Write `docs/telegram.md` and update `docs/security.md` with the owner allowlist and bot-token handling.
- Run the bot locally against a real Telegram bot token only as a manual check. Default tests use a fake transport. The real token stays in the local `.env` and never enters git.

**Docs**

- `docs/telegram.md`
- update `docs/security.md`
- update `docs/setup.md`

**Tests**

- Unit tests for allowlist, mapping, ignored users, and reply shaping.
- Tests that a non-owner update never reaches the agent.
- Fake-transport tests for a text turn through gateway, agent, tools, and reply.

**Cost note**

- Telegram Bot API is free for this use, but default tests still should not need a live bot token.

**Checkpoint**

- From the phone, the owner can send text and receive a text reply while the development computer is on.

---

## Step 15 — Speech-to-text

**Goal.** Accept a finished Telegram voice note and turn it into Portuguese text for the same agent path.

**Depends on.** Step 14.

**Main work**

- Implement the STT interface in `src/jarvis/providers/stt/`.
- First adapter: Groq Whisper, starting with `whisper-large-v3-turbo`, `language=pt`.
- Keep the model name configurable so a later switch to `whisper-large-v3` does not rewrite the gateway.
- Download Telegram voice notes, typically OGG/Opus, and convert if the provider requires it.
- Feed the transcript into the existing internal request path as text, while keeping a reference that the original input was audio.
- Fake STT for default tests. Live Groq transcription is opt-in.
- Document billing awareness: Groq has a 10-second minimum charge, personal volume is cheap, and tests must not transcribe real audio by default.
- Update `docs/voice.md`.

**Docs**

- `docs/voice.md`
- update `docs/telegram.md`

**Tests**

- Unit tests for adapter request shaping, language parameter, error handling, and gateway audio-to-text mapping, using fakes and fixture bytes.
- Live marker test, disabled by default, for one short Portuguese sample if credentials exist.

**Checkpoint**

- A voice note can become text and follow the same conversation path. Spoken replies can still wait until TTS exists; a text reply is acceptable during this step.

---

## Step 16 — Text-to-speech and spoken replies

**Goal.** Make voice the default reply. Text remains available as support.

**Depends on.** Steps 14 and 15.

**Main work**

- Implement the TTS interface in `src/jarvis/providers/tts/`.
- First adapter: Google Cloud TTS, `pt-BR`, Chirp 3 HD as the family to test.
- Keep Cartesia as a second adapter behind the same interface, not necessarily fully tuned yet.
- Convert provider audio into a Telegram-friendly voice format before `sendVoice`.
- Keep spoken replies short. If the answer is a long list, speak a summary and send the full list as text.
- Default reply mode is voice plus text support.
- Fake TTS for default tests. Live synthesis is opt-in because Google billing must be enabled even for free quota, and Cartesia is paid at personal volume.
- Update `docs/voice.md` with provider fallback and the short-reply rule.

**Docs**

- update `docs/voice.md`
- update `docs/telegram.md`
- update `docs/configuration.md`

**Tests**

- Unit tests for reply-mode selection, short-speech summarization policy, adapter interface, and audio-format conversion using fixtures or fakes.
- Tests that a TTS failure still delivers the text reply.
- Live tests remain opt-in.

**Checkpoint**

- The owner can receive a spoken Telegram reply, with text as companion.

---

## Step 17 — Full voice conversation loop

**Goal.** Join STT, agent, tools, worker, and TTS into the normal phone turn.

**Depends on.** Steps 15 and 16.

**Main work**

- Implement the full turn: voice note in, transcript, agent, tools if needed, text reply, spoken reply.
- Keep perceived latency low: enrichment stays in the background; the user hears a reply without waiting for embeddings.
- Surface transcription failure, model failure, and TTS failure in logs and in a short user-facing recovery message.
- Make sure follow-up voice notes still use conversation history.
- Measure and log STT, agent, tool, and TTS durations on the same `request_id`.
- Update architecture docs with the complete sequence.

**Docs**

- update `docs/architecture.md`
- update `docs/voice.md`
- update `docs/logging.md`

**Tests**

- Automated end-to-end tests with fake Telegram, fake STT, fake LLM, fake TTS, and local Postgres.
- Scenarios: voice capture, voice question, ordinary talk, ambiguous capture, due-item question, TTS failure fallback.

**Checkpoint**

- The product loop works locally from the phone with the computer on: speak, get a spoken answer, and find the saved memory later.

---

## Step 18 — Runtime security and privacy audit

**Goal.** Recheck the running system after the full Telegram voice loop exists. Public-repository hygiene already started in Step 0 and continued on every commit. This step audits runtime access, redaction, and database posture.

**Depends on.** Step 17 for the full path. Public-repo rules from Step 0 still apply.

**Main work**

- Audit git history and the current tree: nothing sensitive in git, `.env.example` only, logs redacted. If a secret ever landed in a commit, rotate it.
- Confirm owner allowlisting on every Telegram entrypoint.
- Add or tighten rate limits.
- Keep the Supabase service role on the server only.
- Enable Row Level Security before any client talks to Supabase directly. The phone client must never receive that key.
- If webhooks are introduced, verify webhook secrets.
- Review log redaction against real turn shapes.
- Confirm GitHub secret scanning is enabled and that the rotate-if-leaked procedure in `docs/security.md` is current.
- Review third-party data flow: notes, transcripts, and prompts leave the machine to model and speech providers.
- Add a security-focused test set for allowlist, redaction, and confirmation-gated delete.

**Docs**

- update `docs/security.md`
- update `docs/operations.md`

**Tests**

- Unit and integration tests for allowlist, redaction, missing-secret startup, and delete confirmation.
- No live attack testing against third parties.

**Checkpoint**

- A public clone of the repo cannot run as the owner’s bot and cannot read memory without secrets. Logs from a normal run do not contain note text or keys.

---

## Step 19 — Backups, health, and local operations

**Goal.** Operate Jarvis as a personal system that can be inspected, restarted, and restored.

**Depends on.** Steps 6, 13, and 18.

**Main work**

- Implement periodic memory dumps in `src/jarvis/backup/`, because Supabase Free has no automatic backups.
- Store dumps under `var/backups/` locally, gitignored and cursorignored, and document how they will be stored on the host. Backup files must never be committed.
- Add a restore procedure and test it against local Postgres.
- Add health checks for process, database, and worker lag. These checks should later be callable from CI or from the host after deploy.
- Document start, stop, migrate, backup, restore, and log inspection in `docs/operations.md`.
- Make worker and gateway process entrypoints explicit, even if they run on one machine.
- If a host already exists, automate the periodic backup job there if the vendor allows it. Keep dump files off git and out of CI artifacts.

**Docs**

- `docs/operations.md`

**Tests**

- Integration tests for dump and restore of a small corpus, including conversation history.
- Tests that backup files are not written into tracked source paths.

**Checkpoint**

- A local database can be dumped and restored. Health and logs are enough to see whether the bot, database, and worker are alive.

---

## Step 20 — Provider evaluation and first locked choices

**Goal.** Choose the conversation model, embedding model, and Google voice using real Portuguese checks, without turning evaluation into uncontrolled spend.

**Depends on.** Steps 11, 13, 16, and 17.

**Main work**

- Build a small, documented evaluation harness for the conversation shortlist in `PROJECT.md` section 7.6.
- Test in Portuguese: multi-turn talk, ordinary talk vs capture, tool calls, relative dates, short speakable replies.
- Build a small retrieval evaluation over real or realistic Portuguese notes for the embedding shortlist.
- Listen to Google `pt-BR` Chirp 3 HD voices and decide whether Cartesia is needed.
- Keep these evaluations out of default CI. They call paid or quota-limited APIs and must be run deliberately.
- Record the chosen conversation model, embedding model, embedding dimension, STT model, TTS provider, and voice in `docs/decisions/`.
- If the embedding model is chosen after data already exists, re-embed the corpus.
- Update configuration defaults to the chosen values.

**Docs**

- `docs/decisions/` records
- update `docs/configuration.md`
- update `docs/voice.md`
- update `docs/testing.md` with the evaluation procedure and cost warning

**Tests**

- Default suite still uses fakes.
- The evaluation harness itself can have unit tests for scoring and report shape, with fake providers.

**Cost note**

- This is the first step that is expected to spend API credits on purpose.
- Keep the sample set small.
- Do not add these evaluations to the default automated suite.

**Checkpoint**

- The first version has chosen models and a voice, with the reasons written down.

---

## Step 21 — Backend boundary for the phone client

**Goal.** Keep Telegram as the first client without gluing the backend to Telegram internals, and leave a real HTTP boundary that the dedicated phone client will use in Steps 24–29.

**Depends on.** Steps 4, 14, and 18.

**Main work**

- Confirm that the gateway protocol is client-agnostic: user, text or audio, timestamp, reply preferences.
- Add an authenticated HTTP surface in `src/jarvis/gateway/http/` that the phone client can call. The client itself is built after Step 23.
- Do not treat Telegram allowlisting as auth for the phone client. Design a separate login boundary.
- Do not ship provider keys or the Supabase service role to any client.
- Use HTTPS outside local development once a public surface exists.
- Document this boundary in `docs/architecture.md` and `docs/security.md`.

**Docs**

- update `docs/architecture.md`
- update `docs/security.md`

**Tests**

- Tests that the phone-client surface rejects unauthenticated calls.
- Tests that the same agent path can be reached from the internal protocol without Telegram types leaking inward.

**Checkpoint**

- Telegram still works. The backend is no longer a Telegram-only program.

---

## Step 22 — Always-on hosting, automated deploy, and done-state runtime

**Goal.** Make Jarvis reachable from the phone with the development computer off. If the host was chosen earlier, this step finishes the done-state runtime and any deploy automation that could not land before. If the host is chosen only now, automate deploy and release in this same step.

**Depends on.** Steps 17–21.

**Main work**

- Choose an always-on host from the options in `PROJECT.md` section 7.7, unless that choice was already made and recorded. Sleeping free tiers do not count as done.
- Prefer at least 1 GB RAM.
- Create the Supabase project in `sa-east-1` if that has not already happened, and point production config at it.
- Deploy gateway and worker so they restart after reboot and stay up.
- Put secrets on the host, not in the image or the repo.
- Configure log retention on the host so debugging remains possible after SSH or dashboard access.
- Expose HTTPS for the HTTP phone-client surface, even if the dedicated client is not built yet. Telegram can keep long polling or move to a webhook.
- If using webhooks, verify the Telegram secret.
- Recheck vendor prices before paying. Record the host choice in `docs/decisions/`.
- Automate CD as far as the chosen host allows: after CI passes on `main`, build or sync the app, run migrations, restart gateway and worker, and hit the health checks.
- Automate release as far as practical: tagged versions, changelog or release notes, and a repeatable rollback path.
- Keep production deploy credentials in GitHub Actions secrets or the host secret store. CI on pull requests must not deploy, and must not receive production secrets.
- Write `docs/deployment.md` and update `docs/ci-cd.md` with the real pipeline.
- Keep local development documented separately from the done-state host.
- Keep production secrets on the host only. Deployment files committed to the public repo must not contain tokens, keys, or dump paths with personal data.
- If some deploy step cannot be automated on the chosen vendor, document the remaining manual action and keep everything else automatic.

**Docs**

- `docs/deployment.md`
- update `docs/ci-cd.md`
- update `docs/operations.md`
- update `docs/setup.md`
- `docs/decisions/` host record

**Tests**

- CI still runs lint, types, unit, integration, coverage, and secret scan on every commit, without production secrets.
- After an automated deploy, run the health checks. A phone smoke check can still be manual: send a text message and a voice note with the computer off.
- Default automated tests still run locally and in CI without calling paid providers.

**Checkpoint**

- The owner can use Jarvis from the phone while the development computer is off.
- A green commit on `main` can reach the host with as little manual deploy work as the vendor allows.

---

## Step 23 — Telegram milestone: coverage, documentation, and hosted backend

**Goal.** Close the remaining gaps for the Telegram backend so it matches `PROJECT.md`, this plan, and the documentation set. This is a milestone, not the end of the project. The dedicated phone client starts in Step 24.

**Depends on.** Steps 0–22.

**Main work**

- Fill missing unit and integration tests, especially around capture policy, retrieval modes, reminder ranges, delete confirmation, worker failure, allowlisting, and redaction.
- Raise coverage to the agreed bar. Default CI remains free of paid calls.
- Walk the documentation index and write any missing feature or architecture docs.
- Confirm README setup, local run, test commands, live-test warnings, backup, deployment, and the CI/CD pipeline.
- Re-read `PROJECT.md` requirements against the running system:
  - capture of events, reminders, facts, and notes
  - retrieval by meaning, period, and category
  - due items on request
  - conversation, not only commands
  - voice default, Portuguese, Brazil time
  - owner-only Telegram access
  - permanent delete confirmation
  - always-on phone use
  - public code, private secrets
- Fix remaining defects found in that pass.
- Record any accepted limitations of the Telegram milestone, such as no proactive reminder push and no Google Calendar. The dedicated phone client is not a limitation; it is Steps 24–29.

**Docs**

- every backend file in the documentation set
- update `README.md`
- update this plan only if a step was intentionally changed during the build

**Tests**

- Full default suite green: lint, types, unit, integration, coverage, secret scan, on every commit.
- If CD exists, confirm that `main` deploys without a manual copy to the host.
- Optional live smoke tests run once by hand after deployment, with cost awareness.

**Checkpoint**

- The Telegram backend is documented, tested, hosted, and usable from the phone with the computer off. The project continues with the dedicated phone client.

---

## Step 24 — Research the dedicated phone client

**Goal.** Decide how to build a phone client that opens in one or two taps and holds a multi-turn conversation. Do this before writing the client. Telegram remains available; this client exists because Telegram voice is too many taps: one control to record or send audio, another to play the reply, every turn.

**Depends on.** Step 23.

**Main work**

- Write a research note in `docs/phone-client.md` and a decision record in `docs/decisions/`. Do not lock the stack before this research.
- Compare at least these options against the product goal:
  - installed PWA
  - native Android app
  - thin hybrid, such as a native shell around a web conversation view
  - other phone shortcuts only if they can actually support multi-turn voice with one or two taps
- Define the target interaction:
  - one or two taps from the home screen or lock-adjacent entry open Jarvis already in a conversation
  - the user can speak, hear the reply, and speak again without returning to a bot chat and without a separate play button for every answer
  - text stays available as support
  - the session can last several turns: capture, follow-up, correction, due-item question, ordinary talk
- Research Android constraints in detail, including:
  - microphone permission prompts and denial recovery
  - Chrome vs installed PWA vs WebView vs native `AudioRecord`
  - autoplay rules for spoken replies after the first user gesture
  - screen lock, app backgrounding, and incoming calls interrupting capture or playback
  - HTTPS requirement for microphone access
  - Bluetooth headsets and audio focus
  - battery and whether the first phone client needs always-listening or only tap-to-talk
  - home-screen install, WebAPK behavior, and updates
  - Android version differences that affect mic, notifications, or background audio
- Research the matching iPhone constraints if the owner may use iOS later. The first phone target can still be Android if that is the daily device, but the research must say so explicitly.
- Research auth for a personal client: device-bound login, passkey, or another owner-only method. Telegram user-id allowlisting does not carry over.
- Research transport: request/response turns vs streaming audio. The first phone client may stay turn-based if that is more reliable, as long as the turn itself is direct: speak, hear, continue.
- List failure modes and likely bugs before implementation: permission loops, silent autoplay blocks, duplicate sends, lost turns on flaky mobile data, TTS starting before the transcript is shown, and the client accidentally holding provider keys.
- Choose the first client stack and record why the rejected options failed the one-or-two-tap, multi-turn, Android constraints.
- Include CI/CD in the research: how the chosen client will be tested on every commit, and how it will be released or published. A PWA can often deploy with the backend host. A native Android app may need a separate build and install path.
- If a short spike is needed to prove microphone capture or autoplay on the real phone, keep it local, disposable, and free of production secrets.

**Docs**

- `docs/phone-client.md`
- `docs/decisions/` phone-client stack record
- update `docs/architecture.md`
- update `docs/security.md`

**Tests**

- No full client suite yet.
- If a spike is kept, add a note of what was proven on device and what is still unknown.

**Checkpoint**

- There is a written choice of client stack, interaction model, auth approach, and Android risks. Implementation has not started on a guess.

---

## Step 25 — Phone-client API, auth, and conversation contract

**Goal.** Turn the Step 21 HTTP boundary into the contract the chosen phone client will actually use.

**Depends on.** Steps 21, 23, and 24.

**Main work**

- Implement or complete `src/jarvis/gateway/http/` for authenticated multi-turn conversation.
- Support text turns and audio turns. Audio may be uploaded as a finished clip for the existing STT path, unless Step 24 chose streaming.
- Return reply text and spoken audio in a form the client can play immediately, without a second user tap.
- Keep conversation history and `request_id` correlation across turns in one phone session.
- Implement owner-only auth that is independent of Telegram. Unauthenticated calls fail closed.
- Keep provider keys, bot tokens, and the Supabase service role on the server.
- Add rate limits, request-size limits, and HTTPS requirements outside local development.
- Document the API in `docs/phone-client.md`: login, turn request, turn reply, errors, and audio formats.
- Do not put secrets in client example configs committed to the public repo.

**Docs**

- update `docs/phone-client.md`
- update `docs/architecture.md`
- update `docs/security.md`
- update `docs/configuration.md`

**Tests**

- Contract tests for auth rejection, text turns, audio turns with fake STT/TTS, multi-turn history, and error replies.
- Tests that the HTTP adapter reaches the same agent path as Telegram.
- No paid provider calls in the default suite.
- Add these HTTP contract tests to the per-commit CI pipeline.

**Checkpoint**

- A local HTTP client or test can log in and complete several conversation turns against the backend.

---

## Step 26 — Phone client shell: open, sign in, and multi-turn text

**Goal.** Put a real client on the phone that opens in one or two taps and can already hold a typed multi-turn conversation.

**Depends on.** Step 25.

**Main work**

- Create `clients/phone/` using the stack chosen in Step 24.
- Make the installed or home-screen entry open Jarvis ready to talk, with at most one extra tap after launch if the OS requires a permission or unlock.
- Implement owner login and session persistence so daily use does not require a long setup.
- Implement the text conversation view: send, receive, follow up, see history for the current session.
- Show enough status for listening, thinking, and error recovery, without exposing tool names or database language.
- Keep the client untrusted: it stores only its own session credential, never provider keys.
- Add client-side logging that is useful for debug and still redacts personal content.
- Document install, login, and local development of the client.
- Add the client lint and unit tests to per-commit CI. If the client can be built automatically, add that build to CI as well.
- If the chosen client is a PWA or other host-served app, extend CD so a green `main` commit can publish the client with the backend.

**Docs**

- update `docs/phone-client.md`
- update `docs/setup.md`
- update `docs/folder-structure.md`
- update `docs/ci-cd.md`

**Tests**

- Client unit tests for session handling, turn rendering, and auth failure.
- Contract tests against a fake backend.
- Manual check on the phone: install or add to home screen, open, sign in, send several text turns.
- CI runs the client tests on every commit, still without paid APIs.

**Checkpoint**

- From the phone, the owner can open Jarvis in one or two taps and type a multi-turn conversation.

---

## Step 27 — Direct voice conversation on the phone client

**Goal.** Make voice the default path on the dedicated client: speak, hear the reply automatically, continue the same conversation.

**Depends on.** Step 26.

**Main work**

- Add microphone capture for a turn, with a clear start and stop that does not depend on Telegram's voice-note UI.
- Send the captured audio through the phone-client API and play the spoken reply automatically when the turn returns.
- Keep text on screen as support while audio plays.
- After playback, leave the session ready for the next turn with as little extra tapping as the chosen stack allows. The target is a continuous conversation, not record-then-hunt-for-play.
- Handle barge-in or interruption at least simply: a new turn can start after the reply, and a failed playback still leaves the text reply visible.
- Keep spoken replies short, same as the Telegram path. Long lists stay readable as text, with a spoken summary.
- Cover permission denial, empty audio, STT failure, model failure, and TTS failure with a short recovery message.
- Log client and server timings for capture, upload, agent, and playback on the same `request_id`.

**Docs**

- update `docs/phone-client.md`
- update `docs/voice.md`
- update `docs/logging.md`

**Tests**

- Automated tests with fake microphone, fake audio player, and fake backend for a multi-turn voice session.
- Tests that a TTS or playback failure still shows text.
- Default tests do not call paid STT or TTS.

**Cost note**

- Manual voice checks on the phone use the real STT and TTS providers and can cost money. Keep those checks short.

**Checkpoint**

- The owner can open Jarvis, speak, hear the answer, and speak again in the same session.

---

## Step 28 — Android and device hardening for the phone client

**Goal.** Make the chosen client survive real phone conditions, especially Android.

**Depends on.** Step 27.

**Main work**

- Test on the owner's actual Android phone, not only on a desktop browser.
- Fix microphone permission, first-run prompts, and permission denial.
- Fix autoplay or audio-focus problems that would force a play tap after every reply.
- Check installed-app vs browser-tab behavior, home-screen launch, and resume after the app was backgrounded.
- Check screen lock, incoming call, notification interruption, and Bluetooth headset routing.
- Check flaky mobile data: retry, duplicate-turn protection, and a visible failed-turn state.
- Check HTTPS, mixed content, and certificate problems against the always-on host.
- If Step 24 kept iPhone in scope, repeat the same class of checks there. If iPhone is out of the first phone-client version, record that.
- Update the research notes with what actually failed on device and what was fixed.
- Keep any device-specific workaround documented in `docs/phone-client.md`.

**Docs**

- update `docs/phone-client.md`
- update `docs/deployment.md`
- update `docs/security.md`

**Tests**

- Automated tests for the failure states that can be simulated: permission denied, network error, playback blocked, expired session.
- A written manual device checklist for the cases that need a real phone.

**Checkpoint**

- On the real phone, a multi-turn voice conversation survives the common Android interruptions that would otherwise send the user back to Telegram.

---

## Step 29 — Phone client tests, docs, hosting, and project finish

**Goal.** Finish the dedicated phone client and close the project against the full definition of done.

**Depends on.** Steps 24–28.

**Main work**

- Fill remaining phone-client unit, contract, and UI tests. Default CI still avoids paid APIs.
- Deploy the client against the always-on HTTPS backend, preferably through the automated pipeline. The development computer stays off.
- Confirm the client never ships provider keys or the Supabase service role.
- Confirm Telegram still works as a second door to the same backend.
- Confirm CI runs on every commit and that CD/release covers backend and phone client as far as the chosen stack allows.
- Walk `docs/phone-client.md`, `docs/ci-cd.md`, and the rest of the documentation set.
- Re-read `PROJECT.md` and this plan against the running system, including the phone client.
- Record accepted limitations, such as no proactive reminder push, no Google Calendar, and no always-listening wake word unless Step 24 explicitly included it.

**Docs**

- every file in the documentation set, including `docs/phone-client.md`
- update `README.md`
- update this plan only if a step was intentionally changed during the build

**Tests**

- Full default suite green, including phone-client tests and secret scan.
- Manual smoke check from the phone with the computer off: open in one or two taps, several spoken turns, memory save and retrieval.

**Checkpoint**

- The project can be called finished: documented, tested, hosted, usable from Telegram, and usable from the dedicated phone client.

---

## Suggested implementation order and early checkpoints

The steps are sequential, but a few moments are useful places to pause and try the system:

| After step | What can already be tried |
| --- | --- |
| 0 | Public-repo baseline: ignore files, Cursor ignore, secret-safe first commit, CI/CD docs started |
| 3 | Test command, coverage, live-test gate, per-commit CI and secret scan |
| 5 | CI applies migrations against disposable Postgres |
| 6 | Write and read memory in local Postgres |
| 9 | Drive tools without an agent |
| 11 | Local text conversation with a fake or manually configured model |
| 14 | Owner-only Telegram text chat |
| 17 | Full local Telegram voice loop from the phone |
| 22 | Same Telegram loop with the computer off, preferably after an automated deploy |
| 26 | Phone client opens and holds a typed multi-turn conversation |
| 27 | Phone client speaks, plays the reply, and continues |
| 28 | Same voice session on the real Android phone |

These checkpoints do not change the completion rule. The Telegram backend milestone is Step 23. Jarvis is done after Step 29.

---

## What this plan deliberately postpones

These items are outside the finished first project unless a later decision pulls them in:

- proactive reminder push notifications
- Google Calendar sync
- WhatsApp
- streaming live voice, unless Step 24 finds it necessary for the phone client
- always-listening wake word, unless Step 24 finds it necessary
- passive always-on recording
- Redis, unless the Postgres job table proves insufficient

The dedicated phone client is not postponed. It is Steps 24–29. The backend should also not make a later reminder scheduler harder.

---

## Definition of done

Jarvis is complete when all of the following are true:

1. The owner can talk to Jarvis from Telegram, by text or voice, in Portuguese.
2. The owner can also open the dedicated phone client in one or two taps and hold a multi-turn conversation, speaking and hearing replies without Telegram's per-message record and play buttons.
3. Jarvis replies with voice by default and keeps text as support.
4. Notes, facts, events, and reminders can be saved, found, updated, and deactivated.
5. Due items can be retrieved by day, week, or date in Brazil time.
6. Ordinary conversation is possible, and unclear capture is confirmed before saving.
7. Permanent deletion always asks for confirmation.
8. Memory lives in Supabase PostgreSQL + pgvector, with local dumps as backup.
9. Only the owner can use Telegram or the phone client. The phone client has its own login.
10. Secrets are not in the repository, Cursor cannot read the real `.env` and other blocked secret files, and logs do not expose personal memory or credentials.
11. Default automated tests are broad, passing, and free of paid API calls.
12. Architecture and feature docs explain the system without depending on code comments.
13. The system runs on an always-on host and answers from the phone with the development computer off.
14. Every commit runs the automated checks, and deploy plus release are automated as far as the chosen host and phone-client stack allow.
