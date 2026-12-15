# Project brief: Plytix — API testing

<!-- Run /kickoff: Claude interviews you and fills this in. "unknown" is a valid answer. -->

## 1. Goal
What the client needs and why, in 2–3 sentences.
Success: every operation and every approved use case has a status backed by a saved Bruno example, approved flows run automatically, and the client gets a findings report.

## 2. Context
- Product: <what the API does, industry>
- Audience of the docs: <developers, partners, internal>
- Spec: <file in reference/, version, source>
- Sandbox: <URL, limits, resets, how to get credentials>
- Webhooks: <none / list of events / unknown>. Signing scheme and secret: <known / unknown>
- Browser-only steps (3DS, hosted checkout, OAuth consent): <known / unknown>
- Existing docs or previous work: <links>

## 3. Deliverables
- Bruno collection: endpoint cases and use-case flows (evidence, runnable)
- `ledger/` (the only source of status)
- Generated READMEs per tag and per flow (flow READMEs feed the docs guides)
- `reports/report.md` for the client: issues in plain words, with what we need from them (reviewed before sending)
- <other: guides to write, spec corrections to propose>

## 4. Use cases
- Person guiding the test: <name>
- Requested so far: <UC list with one line each, or "none yet: propose from the spec for my approval">

## 5. Known vs unknown
- Known: <scope, auth method, priority tags>
- Unknown: <undocumented endpoints, status gating, rate limits, webhooks>

## 6. Constraints
- Deadlines: <dates>
- Never edit reference/ (client spec). Spec problems become findings.
- No credentials in files; collection/.env only. Never call production.
- <client-specific: data we must not create, accounts we must not touch>

## 7. Results standard
Follow docs/standards.md (IDs, statuses, failure categories, evidence, re-run rule).

## Planning request
Read this brief, CLAUDE.md and docs/standards.md. In plan mode, write docs/PLAN.md:
1. Roadmap: one line per phase, marked discovery or delivery. Expected shape:
   0 harness setup, 1 spec intake, 2 use-case intake, 3 endpoint testing (one tag per
   session), 4 flow testing (one flow per session), 5 report and docs handoff.
   Adapt it to this project and say why.
2. Phase 0 in full detail. The scripts already exist; Phase 0 configures them:
   spec in reference/, `scripts/inventory.py` run, tag codes reviewed in ledger/tags.csv,
   collection/opencollection.yml auth and environments/sandbox.yml set, collection/.env
   filled by me, docs/config.md first version, one smoke case scaffolded and passing.
   Done when: inventory count = spec operation count, the smoke case passes through
   scripts/run.sh, and scripts/check.py reports 0 errors.
3. Priority order of tags for Phase 3, with a reason for each.
4. Open questions, and which phase answers each.
Do not detail phases 1–5 yet. Ask me questions first if anything is unclear.
Once the plan is approved and written, commit it (`api-test: plan: roadmap and Phase 0`) and tell me the next step is `/start-phase`.
