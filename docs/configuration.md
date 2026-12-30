# Configuration

Jarvis loads typed settings from environment variables. Local development may also read a `.env` file. `.env.example` is the committed template and contains placeholders only.

Startup fails fast when a required setting is missing or still a placeholder. Error messages name the field. They do not print secret values.

## Required settings

| Variable | Secret | Notes |
| --- | --- | --- |
| `TELEGRAM_BOT_TOKEN` | yes | Bot token. `replace-me` is rejected. |
| `TELEGRAM_OWNER_USER_ID` | no | Numeric owner id. Must be greater than 0. Usernames are not accepted. |
| `DATABASE_URL` | yes | PostgreSQL URL. A placeholder password such as `replace-me` is rejected. |

## Optional settings

| Variable | Default | Secret | Notes |
| --- | --- | --- | --- |
| `TIMEZONE` | `America/Sao_Paulo` | no | IANA timezone. Brazil's practical default. |
| `LANGUAGE` | `pt` | no | Default reply language. |
| `LOG_LEVEL` | `INFO` | no | One of `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`. |
| `STT_MODEL` | `whisper-large-v3-turbo` | no | First Groq Whisper model. |
| `TTS_PROVIDER` | `google` | no | First TTS provider to evaluate. |
| `TTS_VOICE` | unset | no | Google voice stays unlocked until listening tests. |
| `CONVERSATION_MODEL` | unset | no | Unlocked until model evaluation. |
| `EMBEDDING_MODEL` | unset | no | Unlocked until retrieval evaluation. |
| `GROQ_API_KEY` | unset | yes | Needed later for STT. Placeholder values are treated as unset. |
| `GOOGLE_APPLICATION_CREDENTIALS` | unset | yes | Path to a local Google credential file. The file itself never enters git. |
| `OPENAI_API_KEY` | unset | yes | Optional provider key. |
| `ANTHROPIC_API_KEY` | unset | yes | Optional provider key. |
| `VOYAGE_API_KEY` | unset | yes | Optional provider key. |
| `CARTESIA_API_KEY` | unset | yes | Optional fallback TTS key. |
| `OPENROUTER_API_KEY` | unset | yes | Optional router key. |
| `JARVIS_LIVE_TESTS` | `0` | no | Live paid-provider tests stay off unless this is `1`. |

## Local file

1. Copy `.env.example` to `.env`.
2. Replace placeholders with local values.
3. Keep `.env` out of git and out of Cursor. Both ignore files already block it.

The example database URL is a local placeholder:

```text
postgresql://jarvis:replace-me@localhost:5432/jarvis
```

That URL is safe to commit because the password is not real. A real hosted URL belongs only in `.env` or a host secret store.

## What is not configured yet

The always-on host is still unlocked. No vendor has been chosen, so there is no hosting decision record yet.

Provider keys can stay unset until the matching adapter exists. The process still needs the three required settings so later steps can fail closed instead of starting half-configured.
