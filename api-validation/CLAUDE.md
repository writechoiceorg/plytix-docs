# Project: Plytix API testing
Goal: verify the Plytix API against its spec and document the real workflows developers need. Brief: @docs/brief.md

# Where things are
- Plan: docs/PLAN.md (current phase only) · Progress log: docs/PROGRESS.md
- Standards (IDs, statuses, categories, evidence, commits): @docs/standards.md
- Project facts (environments, auth, fixtures, gating): docs/config.md
- Client spec: reference/ (read-only) · Use case requests: usecases/
- Bruno collection: collection/endpoints/<TAG>/ and collection/flows/UC-NNN-<slug>/
- Webhooks: webhooks/config.yml (signing scheme), webhooks/contracts/ (one JSON Schema per event)
- Status: ledger/*.csv is the ONLY place status lives
- Results for people: reports/findings.md (the team's page: open findings by endpoint and severity) · reports/changes.md (what each run changed) · reports/report.md (the client report, built from ledger/issues.csv; `/client-report` prepares it)

# Commands
- Setup checklist: `python3 scripts/doctor.py`
- Where are we: `python3 scripts/status.py` · what to run: `python3 scripts/status.py --todo`
- Spec to ledger: `python3 scripts/inventory.py` · new spec from its source: `python3 scripts/spec.py check|pull` (or `/spec-update`)
- New files: `python3 scripts/scaffold.py case <op_id> --categories happy,auth` (one case, titled with what it tests: `--categories required --what "name missing"`) · `scaffold.py flow UC-001` · `scaffold.py step UC-001 <op_id> --title "..."`
- Run and record: `scripts/run.sh <path|tag:TAG|todo|all|finding:F-NNN>` (saves examples, updates the ledger, rebuilds docs and reports)
- Ledger edits: `python3 scripts/ledger.py set <ID> key=value` (a case's `category=` or `title=` also renames its file) · `ledger.py finding --ref <ID> --category ... --param <field> --summary ... --expected ... --actual ...`
- Already-answered behaviors: `python3 scripts/status.py --known --tag <TAG>` · `ledger.py dismiss F-NNN --verdict correct|incorrect --source "..."` · `ledger.py import-known <file.csv>`
- Client report issues: `python3 scripts/ledger.py issue --audience engineering|docs|account --title ... --impact ... --action ... --findings F-001,F-002` · `ledger.py show I-NNN`
- Validate: `python3 scripts/check.py` · Generate READMEs and reports: `python3 scripts/build_docs.py`
- Flows with a browser step (hosted page, 3DS): the user runs `python3 scripts/browser.py UC-NNN` (opens a local page, catches the return, runs the rest)
- Webhooks: `scripts/webhooks.sh start|status|test|stop` · `python3 scripts/webhooks.py list|show|validate` · `scaffold.py webhook UC-001 <event.type> --match "..."`

# Rules
- IMPORTANT: if docs/PLAN.md still says "Empty until", the project isn't set up: run the kickoff skill (or tell the user to run `/kickoff`) before anything else.
- IMPORTANT: start every other session with status.py. Do not read READMEs, results/ or whole ledger files to find out where things stand.
- Do not re-run passing cases; run only what `status.py --todo` lists, unless the user asks for a regression.
- Never edit reference/, ledger/operations.csv or generated READMEs (hooks block it).
- Anything the client reads (issue text, the report summary) has no internal IDs, error codes or our jargon. A feature not enabled on the test account is a blocked case, never a finding.
- Secrets only in collection/.env, used as {{process.env.NAME}}. Never print them.
- Use `curl` only to explore; anything worth keeping becomes a Bruno case, run through run.sh.
- One tag or one flow per session. Delegate with the tag-tester and flow-tester agents.
- This project is one folder of a bigger repo (next to the dev portal). Never read, edit or commit files outside it.
- Commit after each unit of work, following "Commits" in docs/standards.md: `api-test:` prefix, `git add . && git commit -m "..." -- .` from this folder. Only the main session commits, never a subagent.
- When compacting, keep: current phase, IDs in progress, the last run summary.

# How to report to the user
Every status message (end of a task, a phase, an agent's return) uses this shape, and skips empty parts:

```
Done: <what changed, as results: cases passing, flows working, decisions applied>
Findings: <new ones, "F-NNN: one line" each> → reports/findings.md
Needs you: <blockers, questions, decisions; one line each>
Next: <one action>
```

- Talk about results, not about the machinery. Name a script or file only when the user has to run or open it (reports/findings.md, a usecase to approve, a command they must type).
- Numbers come from status.py or the run summary; don't recount by hand.
- No more than 10 lines unless the user asks for detail.
