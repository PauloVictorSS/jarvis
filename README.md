# Jarvis

Jarvis is a personal assistant and second brain for daily phone use.

- Product intent and architecture ideas: [`PROJECT.md`](PROJECT.md)
- Ordered build steps: [`IMPLEMENTATION.md`](IMPLEMENTATION.md)
- Feature and architecture docs: [`docs/`](docs/)

The process can load configuration. Conversation, memory, Telegram, and voice are not implemented yet.

## Local setup

1. Copy [`.env.example`](.env.example) to `.env` and replace the placeholders.
2. Create a virtualenv and install the package:

```bash
python -m venv .venv
python -m pip install -e ".[dev]"
```

3. Start the process:

```bash
python -m jarvis
```

Developer commands for lint, types, and tests are listed in [`docs/setup.md`](docs/setup.md). Settings are listed in [`docs/configuration.md`](docs/configuration.md). The default test command is `python -m pytest`. Live paid-provider tests stay off unless `JARVIS_LIVE_TESTS=1`. See [`docs/testing.md`](docs/testing.md). Recent requests can be listed with `python -m jarvis.logging --list-requests`.

## Where things belong

| Kind | Location |
| --- | --- |
| Product foundation | `PROJECT.md` |
| Implementation plan | `IMPLEMENTATION.md` |
| Backend source | `src/jarvis/` |
| Tests | `tests/` |
| Docs | `docs/` |
| Secrets | local `.env`, copied from [`.env.example`](.env.example). Never commit real values. |
| Logs and backups | `logs/` and `var/backups/`. Private runtime data. |

Read [`docs/security.md`](docs/security.md) before adding any credential.
