---
name: flow-builder
description: Turn an approved use case (usecases/UC-NNN-*.md) into an automated Bruno flow where each step feeds the next, run it, and produce the step-by-step README that docs guides are written from. Use when building, fixing or re-running a use-case flow.
---

# Flow builder

A flow is a real task a developer performs, built from several requests in order, each one using what the previous ones returned. It must run unattended with `scripts/run.sh flows/<folder>`, and its generated README must read like the skeleton of a guide.

Standards: docs/standards.md. Bruno format: endpoint-tester/references/bruno-yaml.md. Webhooks: the webhook-tester skill. Browser steps and other non-HTTP steps: references/async-and-manual-steps.md.

## Before building

1. Read the use case file and `python3 scripts/ledger.py show UC-NNN`.
2. **It must be approved** (`Approved by:` filled in the file, or the `approved` column). If not, stop: summarize the steps as you understand them and ask the person guiding the test to approve.
3. Map every step to a spec operation (grep `ledger/operations.csv`). For each step, write down: inputs it needs, where each input comes from (an earlier step, a fixture, a constant), and what it must keep for later steps.
4. Anything unclear (a step with no matching operation, two possible operations, a step that needs a person) → ask the person guiding the test, one question at a time, before writing files.
5. Reuse what endpoint cases already proved: check the passing case for the same operation for a working body and known quirks (`status.py --tag`, then that case's file).

## Build

1. `python3 scripts/scaffold.py flow UC-NNN`
2. For each step in order: `python3 scripts/scaffold.py step UC-NNN <op_id> --title "<what the developer does>"` (add `--manual` for steps a person must do in a browser: build those as references/async-and-manual-steps.md says, so `scripts/browser.py` can run the flow).
3. In each step file:
   - Inputs: replace hard-coded IDs with variables set by earlier steps (`{{charge_id}}`). A flow creates its own data; only use fixtures for things the API can't create.
   - Keep outputs: `bru.setVar("charge_id", res.body.id);` in the after-response script.
   - Assertions: status, plus the state change that matters for the use case (e.g. `res.body.status eq succeeded`). The last step asserts the "Expected end state" from the use case file.
   - `docs`: write it for a developer following the guide: why this step exists, which fields matter, what to keep. This text goes straight into the generated README.
4. Unique values (emails, references, idempotency keys) use `{{$randomUUID}}` or `{{$timestamp}}` so the flow can run again and again.

## Run and record

1. `scripts/run.sh flows/<folder>`. The summary says how many automated steps passed. A flow with a browser step needs a person: run the steps before it by file to check them, then ask the user to run `python3 scripts/browser.py UC-NNN` (it opens a page in their browser; you can't do the browser part). Two runs in a row still apply.
2. Failing step: diagnose like an endpoint case (endpoint-tester skill). If the API is at fault, record a finding on the flow right away: `python3 scripts/ledger.py finding --ref UC-NNN --step <N> --category <category> --summary "..." --expected "..." --actual "..."` (uses that step's latest saved failure as evidence). Webhook problems go on the event instead (webhook-tester skill).
   - Changing a step's input to get past the problem (a workaround) is fine, but it doesn't fix the finding: it stays open. `run.sh` says so ("passes with a different request than the finding's evidence"). Say in the step `docs` which input avoids the problem.
3. Run it **twice**. A flow that only passes once is not reusable (leftover state, fixed IDs). Fix until two runs in a row pass.
4. `python3 scripts/build_docs.py`, then read the generated `collection/flows/<folder>/README.md` as a docs writer would. Missing explanation → improve the step `docs`, rebuild.
5. Variations listed in the use case become separate flows (UC-NNN with their own file) only if the person guiding the test asks; otherwise mention them in the report back.

## Report back (when run as a subagent)

Use the report format from CLAUDE.md, at most 8 lines: flow status and automation level, steps passed, findings created (F-NNN + summary, then "→ reports/findings.md"), manual steps and what the person must do, questions for the person guiding the test, and the next step. Don't list scripts or files.
