# Logging

Jarvis writes structured JSON logs to stdout and to a rotating file at `logs/jarvis.jsonl`. Each line is one event with a stable name, timestamp, level, and correlation ids.

Logs are private runtime data. `logs/` is gitignored and cursorignored except for `.gitkeep`.

## Correlation

A user turn, and the current process boot, carries:

| Field | Meaning |
| --- | --- |
| `request_id` | One id from intake through the rest of the turn |
| `conversation_id` | Conversation that owns the turn, when one exists |
| `turn_id` | Single turn inside that conversation |
| `component` | Emitter, such as `app`, `gateway`, or `worker` |
| `event` | Stable event name |

`bind_context()` attaches those ids for the duration of a request or job. Later gateway, agent, tool, STT, and TTS work must reuse the same `request_id`.

## Event catalog

| Event | When it is written |
| --- | --- |
| `process.start` | Process boot begins |
| `config.loaded` | Settings loaded successfully. Includes timezone, language, and log level. No secret values. |
| `request.received` | A request or process boot was accepted |
| `request.finished` | The request ended. Includes `outcome` and `duration_ms`. |
| `error` | A handled failure. Includes `error_class`, not secret payloads. |
| `redaction.applied` | One or more fields were redacted before writing |

Later steps must add new events here when they add operations.

## Redaction

Default logs keep identifiers, lengths, categories, durations, and error classes.

- Secret fields such as tokens, passwords, API keys, authorization headers, and database URLs become `[redacted]`.
- User or memory content such as note text and transcripts becomes a length and `user_content` category.
- A known secret value must never appear in captured log output.

## Inspecting logs

List recent requests, newest first. Each line is one `request_id` with start, end, duration, outcome, and whether an error was logged:

```bash
python -m jarvis.logging --list-requests
python -m jarvis.logging --list-requests --since 2026-12-30T12:00:00+00:00 --until 2026-12-30T13:00:00+00:00
python -m jarvis.logging --list-requests --failed-only --limit 10
```

`--list-requests` prints at most 20 summaries unless `--limit` sets another cap. Time, level, event, component, and `request_id` filters choose which requests appear. The summary still uses every event of that request so duration and outcome stay complete.

Recover one request from the default log directory:

```bash
python -m jarvis.logging --request-id REQUEST_ID
```

Useful filters for raw event lines:

```bash
python -m jarvis.logging --file logs/jarvis.jsonl --level ERROR
python -m jarvis.logging --event request.finished --component app
python -m jarvis.logging --since 2026-12-30T00:00:00+00:00 --until 2026-12-30T23:59:59+00:00
```

Without `--list-requests`, the CLI prints matching JSON lines. It exits with status 1 when nothing matches.

## Debugging a failed turn

1. List recent requests in the time window of the failure, for example `python -m jarvis.logging --list-requests --since START --until END`.
2. Copy the `request_id` from a summary, from the process output, or from the first `request.received` line.
3. Run `python -m jarvis.logging --request-id` with that value.
4. Read the sequence: `request.received`, later component events, then `request.finished` or `error`.
5. Use `duration_ms` and `outcome` to see where the turn stopped.
6. Do not paste note text or tokens into logs while debugging. If a secret was written, rotate it.
