# Testing standards

These rules apply to every case, flow and report. Scripts enforce most of them (`scripts/check.py`).

## IDs and names

| What | ID format | Bruno name |
| --- | --- | --- |
| Endpoint case | `<TAG>-<METHOD>-<NNN>`, e.g. `PET-POST-003` | File and request name: ID, title, what it tests, category: `PET-POST-003 Add a pet - name missing (required).yml` |
| Use case / flow | `UC-<NNN>`, e.g. `UC-002` | Folder `collection/flows/UC-002-<slug>/`, requests named `UC-002 Step N - <title>` |
| Finding | `F-<NNN>` | Only in `ledger/findings.csv`; its evidence example is named `F-<NNN> <summary>` |
| Known behavior | `K-<NNN>` | Only in `ledger/known.csv` |

Tag codes come from `ledger/tags.csv` (generated, editable before the first case is created).
Always create files with `scripts/scaffold.py` so IDs and ledger rows stay in sync. Give a case that tests one specific thing `--what` ("name missing", "limit=0"), so the file list reads like a test plan. To change a case's category or title, use `ledger.py set <ID> category=...` / `title="..."`: it renames the file and request, and evidence pointers follow. `check.py` warns when a name says one category and the ledger another.

## Case categories

One case checks one thing. Plan the categories that apply to each operation:

| Category | Checks | Typical assertion |
| --- | --- | --- |
| `happy` | Valid request succeeds with the documented response | 2xx + key response fields |
| `required` | Each required field missing is rejected | 400/422 + error names the field |
| `invalid` | Wrong types, formats, enum values are rejected | 400/422 |
| `auth` | No or bad credentials are rejected (`auth: none`) | 401/403 |
| `errors` | Documented error responses really happen (404, 409...) | Status + error shape matches the spec |
| `pagination` | List endpoints page, filter and sort as documented | Page size, next cursor/page |
| `idempotency` | Repeating a create/payment with the same key is safe | Same resource, no duplicate |
| `other` | Anything else; explain in the case `docs` | |

## Status (cases and flows)

| Status | Meaning |
| --- | --- |
| `pass` | Ran, every assertion passed; a `run pass <date time>` example is saved |
| `fail` | Ran, an assertion failed; needs a failure category |
| `blocked` | Could not run (missing permission, feature off, no fixture); note says why |
| `indeterminate` | Ran, but the result can't be judged (sandbox behaves differently, async result never came); note says why |
| `not-tested` | Planned, never run |

`blocked` and `indeterminate` are different from `not-tested`: a docs page waiting on the answer needs to know which one it is.

## Failure categories

Every `fail` gets exactly one:

| Category | Meaning | Becomes |
| --- | --- | --- |
| `api-defect` | The API behaves wrongly | Finding for client engineering |
| `spec-mismatch` | The API works but differs from the spec | Finding for the client; spec fix suggestion |
| `docs-gap` | Correct behavior, but undocumented or unclear | Finding for us (docs) |
| `test-defect` | Our test is wrong | Fix the test and re-run; not reported |
| `environment` | Sandbox down, data reset, rate limit | Re-run; not reported |

## Severity (findings)

The failure category says whose problem a finding is. The severity says how urgent it is, and orders `reports/findings.md`. Every finding gets one; `ledger.py finding` defaults it from the category, so set `--severity` only when the default is wrong.

| Severity | Meaning | Default for |
| --- | --- | --- |
| `blocker` | The endpoint can't be used, or errors on valid input | `api-defect` |
| `contradiction` | The spec says one thing, the API does another (e.g. spec says `string`, API accepts any type) | `spec-mismatch` |
| `question` | It works, but the spec is incomplete or ambiguous | `docs-gap` |

An `api-defect` that doesn't stop anyone (accepts bad data but works) is a `contradiction`, not a `blocker`.

## Keeping findings few

- One finding per parameter per problem. Give it `--param` (field, query parameter or header; dotted for nested fields, `owner.name`), so the page groups it under its endpoint.
- Same root cause on several fields (every field accepts any type) = one finding that lists them, not one per field.
- Before planning a tag, read what the team already confirmed: `python3 scripts/status.py --known --tag <TAG>`. Don't raise those again; assert them as they are.
- A feature or provider not enabled on the test account ("not authorised to use this service", "provider not configured") is not a finding: the case is `blocked`, with a note saying what needs enabling. It reaches the client as an `account` issue.

## Client report (issues)

`reports/report.md` is for the client, built from `ledger/issues.csv`. An issue is one root cause, in plain words: `title`, `impact` (what happens, why it matters), `action` (what we need from them), and `audience`, which says who acts:

| Audience | Who acts | Links |
| --- | --- | --- |
| `engineering` | Their engineers fix the API | Findings (`api-defect`, and `spec-mismatch` where the API is wrong) |
| `docs` | Whoever owns the spec and docs corrects them | Findings (`spec-mismatch`, `docs-gap`) |
| `account` | Whoever manages the test account enables something | Blocked cases and flows |

- Same cause on many endpoints = one issue. The report lists the endpoints from the linked findings.
- Issue text never has internal IDs, error codes, operationIds, schema class names or our category and severity words. `check.py` warns when it does. Codes and real responses are in the report's appendix.
- `python3 scripts/ledger.py issue ...` creates and links; `/client-report` walks through it. Findings not linked to an issue are left out of the report, and `check.py` lists them.
- The report is a draft until a person has read it as the client would. Always review it before sending.

## Known behaviors

`ledger/known.csv` holds what the team already confirmed, right or wrong, so the same question is never asked twice.

- When the person reviewing findings says "we already knew that": `ledger.py dismiss F-NNN --verdict correct|incorrect --source "<who, when>"`. The finding becomes `known` and leaves the open list.
- A list from the client or another team: `ledger.py import-known <file.csv>` (columns `op_id,param,behavior,verdict,source`), or one at a time with `ledger.py known`.
- `ledger.py finding` refuses a new finding on an operation and parameter a known behavior covers. Verdict `correct`: the API is right, fix the test to assert it. Verdict `incorrect`: a known bug; the case links the `K-NNN` and isn't re-run.

## Webhooks

- Each event type is a row in `ledger/events.csv`, with the same statuses and failure categories as cases.
- Each event type has a contract in `webhooks/contracts/<type>.schema.json`. `x-source` says where it comes from: `spec` (never edited), `docs` (written from the client's docs) or `observed` (drafted from a capture; proves nothing alone and must be flagged in the report).
- A webhook is tested by a wait step in a flow that matches the resource the flow created and asserts `res.body.validation.ok`.
- Contract failures are `spec-mismatch`; undocumented fields are `docs-gap`; a signature that fails with the right scheme and secret is `api-defect`.
- In the webhook reference, a field documented but never seen in a real event is not confirmed.

## Evidence

- A finding without a saved Bruno example (real request and response) is not reported.
- `scripts/run.sh` saves examples automatically: `run pass <date time>` (only the latest is kept) and `run fail <date time>` (the last 3 are kept). An example a finding points to is never removed. Examples with any other name are never touched; give an example a descriptive name to keep it permanently.
- Record a finding right after the run that shows the problem, so its evidence is that run. `ledger.py finding` names that example `F-NNN <summary>`, so it is permanent and easy to find in the Bruno app. A failure example is renamed; a pass example (a docs gap on a passing request) is copied, so the case or flow step keeps its pass.
- The finding also remembers what the request sent (method, URL, params, body). A later pass counts as "no longer reproduces" only if the request sent the same thing. If the input changed (a flow working around the problem), `run.sh` says so and the finding stays open. Findings recorded before this existed get it from their next failing run; until then a pass is reported as "can't show it's the same request".
- Each finding on `reports/findings.md` shows expected, actual, what the spec says (from `--param`, or `--spec <JSON pointer>`), and the real request and response. To check it again: `scripts/run.sh finding:F-NNN` says whether it still reproduces.
- Secrets are redacted in saved examples. Check before sharing anyway.

## Re-running

A case or flow runs again only if it is `not-tested`; failed for a reason we can fix (not classified yet, `test-defect`, `environment`); stale (its operation changed in a new spec version); linked to a finding the client marked `resolved`; or when the user asks for a regression (`scripts/run.sh all`). Known failures waiting on the client are not re-run. `scripts/status.py --todo` lists exactly these.

Every run prints what changed (first runs, status changes, how many were skipped as already proven) and adds a line to `reports/changes.md`. A run with nothing to do says so.

## Spec updates

The spec's source (URL or file) is in `docs/spec-source.yml`. `python3 scripts/spec.py check` says which operations changed without touching anything; `spec.py pull` replaces the spec in `reference/` and runs `inventory.py`, which marks the cases of changed operations stale. Then `scripts/run.sh todo`. `/spec-update` does all of it.

## Commits

One commit per unit of work, so changes never pile up and the git log reads as a progress log. Only the main session commits; agents return and the main session commits their work.

The project usually lives in one folder (e.g. `api-validation/`) of a bigger repo, next to the dev portal. So every message starts with `api-test:`, and every commit stays inside this folder.

| When | Message |
| --- | --- |
| Brief written or changed | `api-test: setup: project brief` |
| Plan written or re-planned | `api-test: plan: <what changed>`, e.g. `api-test: plan: roadmap and Phase 0` |
| Harness configured (auth, environment, smoke case) | `api-test: setup: <what>`, e.g. `api-test: setup: auth and smoke case passing` |
| A tag tested (tag-tester returned) | `api-test: test(<TAG>): <cases> cases, <pass> pass, <fail> fail[; findings F-NNN..F-NNN]` |
| A flow built or run (flow-tester returned) | `api-test: flow(<UC-NNN>): <status>, <automation>[; findings ...]` |
| A use case written or approved | `api-test: usecase(<UC-NNN>): <requested / approved by ...>` |
| Findings classified or updated by hand | `api-test: findings: <what>`, e.g. `api-test: findings: F-004 marked reported` |
| Client report issues written or updated | `api-test: report: <what>`, e.g. `api-test: report: 6 issues for the client` |
| Known behaviors recorded or imported | `api-test: known: <what>`, e.g. `api-test: known: F-004, F-007 dismissed as correct` |
| New spec pulled | `api-test: spec: <summary from spec.py>`, e.g. `api-test: spec: 3 changed, 1 new operation` |
| Phase closed (`/end-phase`) | `api-test: phase <N>: <name> done` |

- Commit from this folder with `git add . && git commit -m "<message>" -- .` Both parts are scoped to this folder: `git add -A` would stage the whole repo, and a plain `git commit` would also take files someone else staged elsewhere. `.env` and `results/` are git-ignored.
- Run `scripts/check.py` first; don't commit new errors without saying so.
- Messages: lowercase type, imperative or factual summary, numbers from the run summary. No body unless a decision needs explaining.
- No co-author or "generated with" lines: `.claude/settings.json` turns attribution off.
- Never push, amend or rewrite history unless the user asks.

## Where notes go

- What a case or step proves, and how the live API differs from the spec: the request's `docs` field. It feeds the generated READMEs and the guides.
- Status, dates, categories: the ledger, through `scripts/ledger.py`.
- Facts about the environment (auth, fixtures, status gating): `docs/config.md`.
- READMEs, `reports/report.md` and `reports/findings.md` are generated by `scripts/build_docs.py` (and refreshed by `run.sh` and `ledger.py`). Only the summary block in the report is hand-written: no counts and no internal IDs in it. The line above it (operations tested, issues by audience) is generated from the ledger; `check.py` warns when the summary quotes a number the ledger doesn't have, or uses our jargon.
- What the client reads about a problem: the issue's title, impact and action (`ledger/issues.csv`), not the finding's summary.
- A finding should be readable without opening anything else: give it `--param`, `--expected` and `--actual` (one line each) besides the summary.
