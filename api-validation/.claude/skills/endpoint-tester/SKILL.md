---
name: endpoint-tester
description: Plan, build, run and classify endpoint test cases for one tag of the API with Bruno. Use when testing endpoints, adding cases for an operation, re-running failed or stale cases, or classifying failures. Not for multi-step use cases (use flow-builder).
---

# Endpoint tester

You test one tag at a time. Scripts do the fixed work (files, IDs, running, recording, examples); you do the judgment: which cases matter, what the right request is, what a failure means.

Standards: docs/standards.md. Project facts: docs/config.md. Bruno YAML format: references/bruno-yaml.md (read only when editing a file beyond the scaffold).

## Loop for a tag

1. **Where are we.** `python3 scripts/status.py --tag <TAG>`, `python3 scripts/status.py --todo --tag <TAG>` and `python3 scripts/status.py --known --tag <TAG>` (what the team already confirmed). Never read READMEs or results/ to find this out. If `--todo` says nothing to run and no operation lacks cases, stop and report that plainly, with the date the cases were last proven.
2. **Plan cases** (only for operations without cases). Read the operations from `ledger/operations.csv` (grep the tag code, don't read the whole file) and the spec for those operations only. Pick the categories that apply (standards.md table). For a known behavior, assert what the API really does; never plan a case just to raise it again. Skip categories that can't apply (no `pagination` on a create). Typical: `happy` + `required` + `auth` for writes, `happy` + `errors` (404) for reads, `pagination` for lists.
3. **Scaffold.** `python3 scripts/scaffold.py case <op_id> --categories happy,auth`, one call per operation. For a case that tests one specific thing, say what in its title: `scaffold.py case <op_id> --categories required --what "name missing"` (one category per call). If a case turns out to test another category, or its title is wrong: `ledger.py set <ID> category=<category>` or `title="..."`; the file and request are renamed with it. Never rename case files by hand.
4. **Fill in.** In each new file: make the body valid (or invalid on purpose for required/invalid cases), set path variables from fixtures or a setup case, tighten assertions (status + at least one key field), and replace the TODO in `docs` with what the case proves. Check docs/config.md for gating, fixtures and prefixes first.
5. **Run.** `scripts/run.sh endpoints/<folder>` or `scripts/run.sh todo`. Read the summary only.
6. **Classify every FAIL** (section below), then record it: `python3 scripts/ledger.py set <ID> failure_category=<category>`. For api-defect, spec-mismatch and docs-gap, add a finding: `python3 scripts/ledger.py finding --ref <ID> --category <category> --param <field> --summary "<the problem in plain words>" --expected "<what should happen>" --actual "<what happened>"`. Add `--severity` only when the default from the category is wrong (standards.md "Severity"). Write it for a person who hasn't seen the test: "updatePet without name returns 200 and wipes the name", not "PET-PUT-003 assertion failed".
   - **Keep findings few** (standards.md "Keeping findings few"): one per parameter per problem; one shared root cause on several fields is one finding listing them. A reviewer has to read and check each one.
   - If `ledger.py finding` refuses because a known behavior covers it, follow what it says (fix the test, or leave the case linked to the K-ID). Don't use `--force` unless it really is a different problem.
7. **Fix test defects** and re-run just those files. Mark what can't run: `ledger.py set <ID> status=blocked note="<why>"`.
8. **Close.** `python3 scripts/check.py` must show 0 errors; then `python3 scripts/build_docs.py`.

Use `curl` freely to explore a confusing response, but anything you learn that matters becomes a case or a `docs` note. A result that is not in the ledger does not exist.

## Classifying a failure

Ask in this order:

1. **Is our test wrong?** Wrong body, wrong variable, stale fixture, wrong assertion → `test-defect`. Fix it and re-run. Never report it.
2. **Is the environment the problem?** 5xx bursts, timeouts, rate limits, sandbox reset → `environment`. Re-run later.
3. **Does the spec say something different from what the API does?** Different field name, status code, response shape, required field → `spec-mismatch`. The API may be right; the spec is what docs are built from.
4. **Is the behavior correct but undocumented or unclear?** Undocumented required header, hidden limit, error message that explains a rule the docs don't → `docs-gap`.
5. **Is the API simply wrong?** Accepts invalid data, loses data, 500 on valid input, wrong calculation → `api-defect`.

Then the severity: can someone use the endpoint at all? No → `blocker`. Spec and API disagree → `contradiction`. Works, spec unclear → `question`.

When unsure between two categories, pick one and say why in the finding summary. Don't spend more than two runs deciding.

A refusal that is about the account, not the request (feature not enabled, provider not configured), is not a failure category at all: mark the case `blocked` (Diagnosing, below).

## Diagnosing

- **400/422**: read the error body; it usually names the field. Compare with the spec. Try the corrected request with curl before editing files.
- **401/403**: check the environment and `.env` variable names (never print the values), then token expiry (docs/config.md). Permission errors on one feature → `blocked`, not fail.
- **"Not authorised to use this service", "provider not configured", the same refusal on every valid body**: the feature isn't enabled on the test account. `ledger.py set <ID> status=blocked note="<feature> not enabled on the account (<the message>)"`. Never a finding; it reaches the client as an account issue.
- **404 on something that exists**: ID prefix and format, same environment it was created in, every prerequisite step really completed.
- **409/idempotency conflicts**: a reused idempotency key with a different body. Use `{{$randomUUID}}` in the request.
- **2xx with no body** where the spec promises one: possibly async; check docs/config.md "Async and webhooks", otherwise `spec-mismatch`.

## Stop and report to the user when

- the same request fails three times with different valid inputs;
- a permission or feature is not enabled on the test account;
- a prerequisite resource can't be created;
- a decision belongs to the client (is this behavior intended?).

Do not retry the same failing request. Change the approach or stop.

## Report back (when run as a subagent)

Use the report format from CLAUDE.md, at most 10 lines: the tag's numbers and what this run changed (new cases, status changes, skipped as proven, from the run summary), findings created as counts by severity with blockers and contradictions listed by "F-NNN: summary" and questions only counted, then "→ reports/findings.md", blocked cases with reasons, anything the user must decide, and the next step. Don't list scripts or files.
