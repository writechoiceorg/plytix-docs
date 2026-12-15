# Plan

Only the current phase is detailed. Decisions made at planning (2026-12-15, Marcos):
- Tags are derived from the path resource, because the spec tags every operation `v3`.
- The three supplements are merged into one working spec, so the inventory covers them.
- Scope is the 85 operations Plytix marks `public`. Internal, removed, on-hold, pending and review operations (109 in all) are not tested.
- Earlier (September) findings are re-verified in Phase 3, not loaded as known behaviors ([earlier-findings.md](earlier-findings.md)).

## Roadmap

| # | Phase | Type | What and why |
|---|---|---|---|
| 0 | Harness setup | discovery | Done 2026-12-15, see [PROGRESS.md](PROGRESS.md#phase-0-harness-setup-2026-12-15). |
| 1 | Spec intake | discovery | Done 2026-12-15, see [PROGRESS.md](PROGRESS.md#phase-1-spec-intake-2026-12-15): 85 public operations in 10 tags, Phase 3 order approved. |
| 2 | Use-case intake | discovery | Next. Agree which multi-step workflows to test, from the 85 public operations. Nothing is built before approval. |
| 3 | Endpoint testing | delivery | One resource group per session: PROD, BULK, ACCT, PCAT, PFAM, PATT, PAGR, ASST, ACAT, ALST. Each write test creates its own data and cleans it up. |
| 4 | Flow testing | delivery | One approved flow per session. |
| 5 | Report and docs handoff | delivery | `/client-report`, spec correction proposals for the overlays, flow READMEs handed to the guides. |

What changed in this re-plan: Phase 1 is marked done and Phase 2 is detailed. Correction made at the start of Phase 2: the first version of this note said every bulk-job route and the link routes were out of scope. That was wrong. In scope are `GET /-/bulk/-/jobs/{identifier}` (follow one job), and the link routes in the forward direction (product to category, family to attribute, attribute group to attribute). Out of scope are the job list, the job cancel, the generic `/{path}` routes of the supplements, the reverse-direction link routes, the asset and product category and static-list POST and DELETE routes, and everything about relationships and lists of products.

## Phase 2: Use-case intake (discovery)
Goal: a short list of use cases (target 4 to 6), each approved by Marcos and registered as a flow, covering the workflows a developer needs with the 85 public operations.
Inputs: `ledger/operations.csv` (the 85 in scope), `usecases/_TEMPLATE.md`, `docs/earlier-findings.md`, `../fumadocs/content/` (what the live docs already promise; read-only), `docs/config.md`.
Candidate use cases to propose (Marcos decides which to keep, drop or add):
1. **Create, read, update and delete a product** (PROD): the first thing every developer does. Delete only a product the flow created.
2. **Find products with filters, fields and pagination** (PROD): the most used read path, and where earlier findings were densest.
3. **Organise products with categories** (PCAT, PROD): create a category, link a product to it with the `product-categorizations` link routes (product side only).
4. **Define a family with attributes and attribute groups** (PFAM, PATT, PAGR): create an attribute, a group and a family, then link the attribute to the family and to the group with the forward link routes.
5. **Upload an asset and organise it** (ASST, ACAT, ALST): create an asset by URL, then set its category through a PATCH (the category POST route is out of scope); asset lists have only create, read, update and delete.
6. **Bulk-create or bulk-update products** (BULK): send a bulk request, get the 202 and the job id, then follow the job with `GET /-/bulk/-/jobs/{identifier}`. The job list and cancel are out of scope.
7. **Who am I: account, users and memberships** (ACCT): the natural first call of an integration.
Tasks:
1. For each candidate, check every step against `ledger/operations.csv`. Mark steps with no public operation, steps that look async, and steps that need data the account does not have. Drop or shrink a candidate rather than leave a step the API cannot do.
2. Interview Marcos with `/new-usecase`, one use case at a time, with concrete choices taken from the spec. Add any use case Marcos names that is missing.
3. Write each approved use case to `usecases/UC-NNN-<slug>.md` and register it with `scaffold.py flow`.
4. Marcos fills in `Approved by:` for each. Use cases he does not approve stay as drafts and are not built.
5. Decide, per use case, whether it runs before or after its tag's endpoint testing. Proposal: flows run after the tags they use (Phase 4), because a flow is cheaper to build once the endpoint behavior is known.
Outputs: `usecases/UC-001..UC-00N-*.md`, rows in `ledger/flows.csv`, empty flow folders under `collection/flows/`, a one-line summary per use case in PROGRESS.md.
Done when:
- [ ] Each kept use case exists as a file and is registered, proven by `python3 scripts/status.py` listing the flows.
- [ ] Each kept use case has `Approved by:` filled in, proven by `grep -L "Approved by: ." usecases/UC-*.md` listing nothing.
- [ ] Every step of every approved use case maps to one of the 85 operations, recorded in each file.
- [ ] `python3 scripts/check.py` shows 0 errors.
Out of scope: building or running any flow, testing excluded operations, changing the scope, editing `reference/` or anything outside `api-validation/`.

## Phase 3 order (detailed later)
1. **PROD** (12): the core resource; the other groups hang off it.
2. **BULK** (4): new in December, with the 202 response typed only in the supplement.
3. **ACCT** (5): new in December, small.
4. **PCAT, PFAM, PATT, PAGR** (8, 12, 8, 12): setup data that products need.
5. **ASST, ACAT, ALST** (8 each)

## Open questions
1. Does `spec.py check` / `/spec-update` work with the working spec? ~~Answered in Phase 1: yes, it runs the new baseline through the same merge and scope.~~
2. Does the Dev PAT have permission for every in-scope group (accounts, bulk)? Phase 3, per tag; a missing permission makes the case `blocked`, not a finding.
3. Does the account have enough data to test pagination and search (products, assets)? Phase 3 creates its own fixtures if not.
4. Which earlier findings still hold on the Dec 3 spec? Phase 3, per tag (`docs/earlier-findings.md`).
5. Is the bulk request enabled for this account ("large clients only")? Phase 3, BULK session.
6. Does the PAT expire? No expiry is exposed. Ask David; any mid-run 401 is the signal. Phase 3.
7. When Plytix classifies the 40 pending operations, do any join the scope? Phase 5, or earlier if David sends a new visibility decision (then update `docs/visibility.yaml`, rebuild, test what is new).
8. ~~How does a developer follow a bulk job?~~ Answered in Phase 2: `GET /-/bulk/-/jobs/{identifier}` is public, so the flow can poll one job.
9. ~~How does a developer link categories and attribute groups?~~ Answered in Phase 2: the forward link routes are public.
10. Should the results-reviewer agent run at the end of each phase? It was not loaded in this session. Starting Claude fresh from `api-validation/` loads it.

## Script opportunities
- A wrapper that sets the WSL Node PATH, then calls `scripts/run.sh` (a plain shell found the Windows `bru` and failed). Seen again in Phase 1, since every call needed the `export`.
- A check that `work/openapi-merged.json` is newer than `reference/` and `docs/visibility.yaml`, so a stale working spec is caught before an inventory run.
- A one-step `scripts/refresh_spec.sh` that runs `build_spec.py`, `inventory.py` and `spec.py check` in order, since all three were run by hand together twice.
