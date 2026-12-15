---
name: spec-update
description: Check the client's spec source for a new version, pull it in, and re-run only what it changed. Use when the user says the spec or the "record" changed, asks whether the spec is current, or wants to re-test after a spec change.
---

# Spec update

The spec's source is in `docs/spec-source.yml` (`url:` or `path:`). If both are empty, ask the user where the spec comes from, write it there, and go on.

1. `python3 scripts/spec.py check`. It replaces nothing. Tell the user in one or two lines what changed (new, changed, removed operations, version). If nothing changed, say so and stop.
2. Ask before pulling: the pull replaces the spec in `reference/`.
3. `python3 scripts/spec.py pull`. It runs `inventory.py`, which marks the cases of changed operations stale and logs the update in `reports/changes.md`.
4. `scripts/run.sh todo` to re-run the stale cases. Classify any new failure as the endpoint-tester skill says. New operations get cases in a normal tag session, not here.
5. Commit: `api-test: spec: <summary from spec.py>`.

## Report

Use the report format from CLAUDE.md: what the new spec changed, which cases re-ran and what moved (from the "changed:" line of the run), new findings, cases on removed operations that need a decision, and the next step (usually a tag session for new operations).
