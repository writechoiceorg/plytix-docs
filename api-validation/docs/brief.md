# Project brief: Plytix — API testing

## 1. Goal
Verify the Plytix PIM API v3 (December 3, 2026 spec plus the Product Bulk, Bulk Jobs and Accounts supplements) against the live Dev environment, so the developer docs describe what the API really does. Discrepancies become findings for Plytix and inputs for the docs overlays.
Success: every operation and every approved use case has a status backed by a saved Bruno example, approved flows run automatically, and the client gets a findings report.

## 2. Context
- Product: Plytix, a Product Information Management (PIM) platform; the API manages products, assets, categories, families, attributes, relationships and bulk jobs.
- Audience of the docs: developers integrating with Plytix PIM (public developer docs built by WriteChoice).
- Spec: reference/openapi-v3.json (Dec 3, 2026 baseline, received 2026-12-04 from David at Plytix). Supplements in reference/supplements/ (product-bulks, bulk-jobs, backend-accounts-v3) are not merged into the baseline file.
- Sandbox: https://pim.dev.plytix.com/api/v3 (Plytix Dev environment). A personal access token (PAT) is sent as `Authorization: Bearer`, with no token exchange. Provided by Plytix; stored in collection/.env as API_KEY.
- Webhooks: unknown, none expected. Signing scheme and secret: unknown.
- Browser-only steps (3DS, hosted checkout, OAuth consent): none known.
- Existing docs or previous work: earlier live-testing findings in `../bruno-collection/` and `../config/api-testing.config.md` (read-only inputs; never edit from here), and the live docs site in `../fumadocs/`.

## 3. Deliverables
- Bruno collection: endpoint cases and use-case flows (evidence, runnable)
- `ledger/` (the only source of status)
- Generated READMEs per tag and per flow (flow READMEs feed the docs guides)
- `reports/report.md` for the client: issues in plain words, with what we need from them (reviewed before sending)
- Spec correction proposals for the overlay pipeline

## 4. Use cases
- Person guiding the test: Marcos
- Requested so far: none yet; propose from the spec for approval.

## 5. Known vs unknown
- Known: scope is the full V3 spec plus the three supplements; auth is a Dev PAT as Bearer; write tests are allowed on Dev, but only on data the tests create themselves.
- Unknown: priority tags, undocumented endpoints, status gating, rate limits, webhooks, and which endpoints the Dev account is permitted to use.

## 6. Constraints
- Deadlines: none.
- Never edit reference/ (client spec). Spec problems become findings.
- No credentials in files; collection/.env only. Never call production (pim.plytix.com).
- Create, update and delete only test data that the tests create and clean up. Never modify or delete existing records on Dev.
- Never read, edit or commit files outside api-validation/.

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
