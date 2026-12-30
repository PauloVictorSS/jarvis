# 0001 — First coverage threshold

Date: 2026-12-30

## Context

`PROJECT.md` and `IMPLEMENTATION.md` require high automated coverage and leave the first percentage to Step 3. The current package is still the configuration, startup, and logging skeleton.

## Decision

CI fails when `jarvis` coverage is below 80%. The threshold can be raised later as domain, tools, retrieval, and delete confirmation land.

## Consequences

- The default coverage command is `python -m pytest --cov=jarvis --cov-report=term-missing`.
- The first floor is high enough to catch a large untested drop, and low enough that `__main__` modules and unused validation branches do not force getter-only tests.
- Later steps should raise the threshold when real product behavior exists.
