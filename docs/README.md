# Jarvis documentation

This directory holds feature and architecture documentation. Code comments are not a substitute for these files.

Start with the product foundation in [`../PROJECT.md`](../PROJECT.md) and the build plan in [`../IMPLEMENTATION.md`](../IMPLEMENTATION.md).

## Available now

| File | Purpose |
| --- | --- |
| [`folder-structure.md`](folder-structure.md) | What lives in each directory and why |
| [`setup.md`](setup.md) | Local install, env vars, and developer commands |
| [`configuration.md`](configuration.md) | Settings, secrets, defaults, timezone, models |
| [`logging.md`](logging.md) | Event catalog, correlation, redaction, how to debug |
| [`testing.md`](testing.md) | Suites, markers, fakes, live-test gates, coverage |
| [`security.md`](security.md) | Public-repo rules, secrets, dumps, logs, and leak response |
| [`ci-cd.md`](ci-cd.md) | Checks on every commit, later CI/CD, and release intent |
| [`decisions/0000-template.md`](decisions/0000-template.md) | Template for recording open choices after they are made |
| [`decisions/0001-coverage-threshold.md`](decisions/0001-coverage-threshold.md) | First CI coverage floor of 80% |

## Written in later steps

| File | Purpose |
| --- | --- |
| `architecture.md` | Components, fast path, background path, request flow |
| `memory.md` | Memory model, source vs derived records, validity |
| `retrieval.md` | Hybrid search, listings, time filters |
| `tools.md` | Tool surface, side effects, confirmation rules |
| `agent.md` | Agent role, conversation, capture policy |
| `voice.md` | STT, TTS, audio conversion, spoken-reply policy |
| `telegram.md` | Gateway, owner allowlist, message mapping |
| `worker.md` | Background jobs, retries, enrichment |
| `operations.md` | Backups, health, logs, process lifecycle |
| `deployment.md` | Always-on host, done-state runtime |
| `phone-client.md` | Dedicated phone client: open, talk, listen, auth, Android constraints |
| `decisions/` | Dated records of open choices after they are made |
