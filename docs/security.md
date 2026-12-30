# Security

Jarvis is a personal memory system whose source will be public. Security depends on secrets, identity, and least privilege. It does not depend on hiding the code.

This file starts the public-repository baseline. Later steps add runtime controls such as Telegram allowlisting, rate limits, webhook secrets, and phone-client auth. Those later controls do not postpone secret hygiene.

## Public-repository rules

- Secrets stay in environment variables or a secret store. They never enter git.
- `.env.example` contains placeholders only. It is the committed template.
- The real `.env` stays local. Copy `.env.example` to `.env` and fill it on the machine that runs Jarvis.
- Backup dumps stay private. `var/backups/` is gitignored and cursorignored.
- Local logs stay private. `logs/` is gitignored and cursorignored. Logs must later redact personal memory and secrets.
- `.gitignore` keeps secret and runtime files out of git.
- `.cursorignore` keeps the same files out of Cursor's readable set. `.env.example`, source, tests, and docs stay accessible.
- Every commit must be safe to publish: no `.env`, tokens, database URLs with real passwords, backup dumps, raw logs, or personal memory.

If a new secret file or private runtime path appears, update both `.gitignore` and `.cursorignore` in the same change.

## Local and CI checks

`scripts/check-secrets.sh` refuses `.env`, credential files, dumps, private logs, backup files, and obvious secret values. Synthetic database URLs in unit tests are allowed; live provider tokens and private keys are not.

- Local install: `bash scripts/install-git-hooks.sh`
- The pre-commit hook runs the staged-file check.
- CI runs `bash scripts/check-secrets.sh --tracked` on every push and pull request.

Do not skip the hook to land a secret. If a check is wrong, fix the check.

## GitHub secret scanning

The public remote already exists at `https://github.com/PauloVictorSS/jarvis`.

As of Step 0:

- Secret scanning is enabled.
- Secret scanning push protection is enabled.
- Non-provider secret patterns are still disabled. Enable them when repository admin access can change that setting.

Keep secret scanning on. Do not wait for hosting to protect the public repository.

## If a key leaks

If a secret is committed, pasted into a log, or found by secret scanning:

1. Rotate the key immediately at the provider.
2. Replace the local or host secret.
3. Treat git history as public. Deleting the file in a later commit is not enough.
4. Confirm the new value is absent from the working tree, git history, logs, and dumps.

Rotate first. Cleanup comes after rotation.

## What later steps still add

Runtime security is not finished here. Later work still needs:

- owner-only Telegram access by numeric user id
- rate limits
- server-side Supabase service role only
- Row Level Security before any client talks to Supabase directly
- webhook secret verification if webhooks are used
- a separate login for the dedicated phone client
- HTTPS outside local development
- redacted logs

Those controls sit on top of this baseline. They do not replace it.
