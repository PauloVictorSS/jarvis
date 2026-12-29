# Jarvis

Jarvis is a personal assistant and second brain for daily phone use.

- Product intent and architecture ideas: [`PROJECT.md`](PROJECT.md)
- Ordered build steps: [`IMPLEMENTATION.md`](IMPLEMENTATION.md)
- Feature and architecture docs: [`docs/`](docs/)

The backend is not implemented yet. This repository currently holds the public project skeleton, ignore rules, and the secret-hygiene baseline.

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

Read [`docs/security.md`](docs/security.md) before adding any credential. Local install steps arrive with the Python package in a later implementation step.
