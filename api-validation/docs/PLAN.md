# Plan

Only the current phase is detailed. Decisions made at planning (2026-12-15, Marcos):
- Tags are derived from the path resource, because the spec tags every operation `v3`.
- The three supplements are merged into one working spec, so the inventory covers them.
- Scope is the 85 operations Plytix marks `public`. Internal, removed, on-hold, pending and review operations (109 in all) are not tested.

## Roadmap

| # | Phase | Type | What and why |
|---|---|---|---|
| 0 | Harness setup | discovery | Done 2026-12-15, see [PROGRESS.md](PROGRESS.md#phase-0-harness-setup-2026-12-15): 194 operations in 19 tags, PAT works, smoke case passes. |
| 1 | Spec intake | discovery | Next. Cut the working spec down to the 85 public operations, record the earlier findings that apply to them as known behaviors, and approve the Phase 3 scope. |
| 2 | Use-case intake | discovery | Propose use cases from the 85 public operations for approval: product create and update, bulk update with job tracking, assets and categories, accounts. Nothing is built before approval. |
| 3 | Endpoint testing | delivery | One resource group per session, in the priority order below. Each write test creates its own data and cleans it up. |
| 4 | Flow testing | delivery | One approved flow per session. |
| 5 | Report and docs handoff | delivery | `/client-report`, spec correction proposals for the overlays, flow READMEs handed to the guides. |

What changed in this re-plan: the scope shrank from 194 to 85 operations, so nine tag groups drop out entirely (channels, connections, e-catalogs, import profiles, PDF catalogs, product lists, relationship types, relationships, health). The visibility question is answered, and the Phase 3 order is shorter.

## Scope (decided 2026-12-15)

Source: `../fumadocs/upstream/visibility.yaml`, Plytix's decision per operation. Only `public` is tested.

| Status | Operations | Not tested because |
|---|---|---|
| public | 85 | In scope |
| internal | 43 | Plytix: not public. Channels, connections, e-catalogs, import profiles and PDF catalogs (8 each), plus `GET /is_alive`, `GET /is_ready`, `GET /metrics` |
| removed | 8 | All of product-lists |
| on-hold | 1 | `GET /product-relationships`: published schema does not match the live response (FB-024) |
| pending | 40 | New in the spec, not yet classified by Plytix: asset and product category and static-list links, product-relationship types and link routes, bulk job cancel and job list |
| review | 17 | Plytix asked to hold them (D14): categorization and attribute-definition link routes, and the generic `/{path}` routes of the supplements |

In scope per tag: PROD 12, PFAM 12, PAGR 12, PCAT 8, PATT 8, ASST 8, ACAT 8, ALST 8, ACCT 5, BULK 4.

## Phase 1: Spec intake (discovery)
Goal: Phase 3 starts with a working spec that holds only the 85 public operations, and with the team's earlier findings on them recorded as known behaviors, so none is raised twice.
Inputs: `../fumadocs/upstream/visibility.yaml` (read-only), `ledger/operations.csv`, `ledger/tags.csv`, `../bruno-collection/PLYTIX_FINDINGS.md` and `open-items.md` (read-only), `docs/standards.md` ("Known behaviors").
Tasks:
1. Copy the visibility decisions into `docs/visibility.yaml` (a dated snapshot, with a note saying where it came from and that Plytix's file is the source of truth). Teach `scripts/build_spec.py` to drop every operation not marked `public`, and to print what it dropped and why. Rebuild the working spec and re-run `inventory.py`.
2. Clean the ledger: tags with no operations left are removed from `ledger/tags.csv`. Confirm the smoke case `PROD-GET-001` is still in scope.
3. Read the earlier findings and open items. Keep only the ones about the 85 public operations. Turn each confirmed behavior into a row `op_id,param,behavior,verdict,source` and load it with `ledger.py import-known`. Map the old operation ids by method and path; anything that cannot be mapped is listed for Marcos, not guessed.
4. Check `spec.py check` against the working spec. Plytix's next spec drop will list the excluded operations as removed. Make the comparison use the same scope, or have it ignore them, and note the change in `docs/config.md`.
5. Note rate limits and PAT expiry in `docs/config.md`, from a few read-only calls and the response headers.
6. Write the per-tag case estimate for Phase 3 and ask Marcos to approve the order.
Outputs: `docs/visibility.yaml`, updated `scripts/build_spec.py`, `work/openapi-merged.json` (85 operations), `ledger/known.csv`, a scope table in PROGRESS.md.
Done when:
- [ ] `python3 scripts/status.py` shows 85 operations in 10 tags, none from an excluded group.
- [ ] `python3 scripts/build_spec.py` lists 109 operations dropped, by status (43 internal, 40 pending, 17 review, 8 removed, 1 on-hold).
- [ ] Earlier findings on public operations are imported, proven by `python3 scripts/status.py --known --tag PROD` (and the other tags that have findings) listing them.
- [ ] `python3 scripts/spec.py check` reports no operation changed against the current baseline and does not list excluded operations as removed.
- [ ] `python3 scripts/check.py` shows 0 errors.
- [ ] Phase 3 scope and order approved by Marcos, recorded in PROGRESS.md.
Out of scope: testing any excluded operation, writing cases beyond the Phase 0 smoke case, editing `reference/` or anything outside `api-validation/`, building use cases (Phase 2).

## Phase 3 priority order (detailed later)
1. **PROD** products (12): the core resource; the other groups hang off it, and many docs pages depend on it.
2. **BULK** (4): new in December, with the 202 response typed only in the supplement, so it most needs live verification.
3. **ACCT** accounts (5): new in December, small, and `auth-context` is the natural first call for developers.
4. **PCAT, PFAM, PATT, PAGR** (8, 12, 8, 12): setup data that products need; high documentation traffic.
5. **ASST, ACAT, ALST** (8 each)

## Open questions
1. ~~Where does the merged working spec live?~~ Answered in Phase 0: `work/openapi-merged.json`, built by `scripts/build_spec.py`.
2. Does `spec.py check` / `/spec-update` work with the working spec once it is cut to 85 operations? Phase 1, task 4.
3. Does the Dev PAT have permission for every in-scope group (accounts, bulk)? Phase 3, per tag; a missing permission makes the case `blocked`, not a finding.
4. ~~Which operations are public?~~ Answered: 85 (visibility.yaml, 2026-12-15).
5. Does the account have enough data to test pagination and search (products, assets)? Phase 3 creates its own fixtures if not.
6. Which earlier findings still apply to the 85 on the Dec 3 spec? Phase 1, task 3.
7. Is the bulk job lookup enabled for this account ("large clients only")? The job list route is pending and out of scope, so only the 4 bulk product operations are tested. Phase 3, BULK session.
8. Does the PAT expire, and what are the rate limits? Phase 1, task 5.
9. When Plytix classifies the 40 pending operations, do any join the scope? Phase 5, or earlier if David sends a new visibility decision (then update `docs/visibility.yaml`, rebuild, and test what is new).

## Script opportunities
- A wrapper that sets the WSL Node PATH, then calls `scripts/run.sh` (a plain shell found the Windows `bru` and failed).
- A check that `work/openapi-merged.json` is newer than `reference/` and `docs/visibility.yaml`, so a stale working spec is caught before an inventory run.
- A mapper from old `bruno-collection/` operation names to the new operation ids, for the Phase 1 import.
