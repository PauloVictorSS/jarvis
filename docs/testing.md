# Testing

Jarvis uses pytest as the default automated path. Default tests must stay cheap and safe. They never call paid or metered APIs.

## Suites

| Directory | Marker | Default run | Purpose |
| --- | --- | --- | --- |
| `tests/unit/` | `unit` | yes | Fast tests with no network and no paid providers |
| `tests/integration/` | `integration` | yes | Local database and multi-module tests. Empty until Step 5. |
| `tests/live/` | `live` | no | Opt-in paid-provider smoke tests |
| `tests/fakes/` | none | imported by tests | Clock, ids, store, LLM, embeddings, STT, TTS, Telegram |
| `tests/fixtures/` | none | imported by tests | Portuguese product messages |
| `tests/phone/` | none yet | later | Phone-client tests that still must not call paid APIs |

Default `pytest` collects `tests/unit` and `tests/integration` only. It never collects `tests/live`.

## Cost rule

- Unit tests never call Telegram, Groq, Google Cloud, OpenAI, Anthropic, Voyage, Cartesia, OpenRouter, or a live Supabase project.
- Provider behavior is tested through fakes, fixtures, and later contract tests against recorded or synthetic payloads.
- Database tests may use local PostgreSQL + pgvector. They must not depend on a paid hosted project.
- A function that can generate cost is mocked in the default suite, or marked `live`.

CI has no live-test credentials and does not set `JARVIS_LIVE_TESTS`.

## Live-test gate

Live tests stay off unless both of these are true:

1. The command selects the live suite, for example `pytest tests/live`.
2. The environment has `JARVIS_LIVE_TESTS=1`.

Without the flag, a live test is skipped even if someone points pytest at `tests/live`. Ordinary CI and the default local command do not do that.

Run a live smoke later only on purpose:

```bash
JARVIS_LIVE_TESTS=1 python -m pytest tests/live
```

On Windows PowerShell, set `$env:JARVIS_LIVE_TESTS=1` first.

Live smokes can cost money or consume quota:

- Groq Whisper is billed per audio hour, with a 10-second minimum on the current public price.
- Google Cloud TTS needs billing enabled even when a free character quota exists.
- Cartesia TTS is paid at personal volume.
- LLM and embedding calls bill tokens.

Keep live tests few: one short smoke per paid provider is enough. Do not put a live matrix in ordinary CI.

## Fakes

`tests/fakes/` holds the default replacements for later provider and store work:

- `FakeClock` freezes Brazil time and can be advanced
- `SequentialIdGenerator` returns stable ids
- `FakeStore` is an in-memory stub with save, list, deactivate, and delete
- `FakeLLM`, `FakeEmbeddings`, `FakeSTT`, and `FakeTTS` return scripted or deterministic results
- `FakeTelegramTransport` records outbound text and voice without a bot token

These fakes do not open network connections.

## Fixtures

`tests/fixtures/messages.py` stores the Portuguese messages later suites will reuse:

- ordinary talk: `tô cansado hoje`
- clear capture: `anota que troquei o filtro hoje`
- ambiguous capture: `semana que vem tenho consulta marcada no médico`
- due-item question: `o que eu tenho essa semana?`
- category listing: `lista todas as minhas receitas`
- correction: `não, era o filtro do ar, não o da água`
- delete request and confirmation: `apaga essa nota` / `sim, pode apagar`

## Coverage

Coverage measures the `jarvis` package. The first CI threshold is 80%. Raise it later as domain, tools, and retrieval land. Do not chase the number with tests that only read trivial getters.

## Commands

| Task | Command |
| --- | --- |
| Default tests | `python -m pytest` |
| Default tests and coverage | `python -m pytest --cov=jarvis --cov-report=term-missing` |
| Unit tests | `python -m pytest tests/unit` |
| Integration tests | `python -m pytest tests/integration` |
| Live tests | `JARVIS_LIVE_TESTS=1 python -m pytest tests/live` |

See [`setup.md`](setup.md) for the rest of the developer commands and [`ci-cd.md`](ci-cd.md) for the per-commit pipeline.
