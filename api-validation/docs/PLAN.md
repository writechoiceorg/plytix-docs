# Plan

Only the current phase is detailed. Decisions made at planning (2026-12-15, Marcos):
- Tags are derived from the path resource, because the spec tags every operation `v3`.
- The three supplements are merged into one working spec, so the inventory covers them.

## Roadmap

| # | Phase | Type | What and why |
|---|---|---|---|
| 0 | Harness setup | discovery | Build the merged, tagged working spec; run inventory; configure auth and environment; one smoke case passing. Extra work compared with the template because of the single `v3` tag and the supplements. |
| 1 | Spec intake | discovery | Review the inventory against the spec and the earlier findings in `../bruno-collection/` (read-only). Record already-known behaviors with `ledger.py import-known`, so they are not raised again. |
| 2 | Use-case intake | discovery | Propose use cases from the spec for approval: product create to publish, bulk update with job tracking, assets and categories, accounts and memberships. Nothing is built before approval. |
| 3 | Endpoint testing | delivery | One resource group per session, in the priority order below. |
| 4 | Flow testing | delivery | One approved flow per session. |
| 5 | Report and docs handoff | delivery | `/client-report`, spec correction proposals for the overlays, flow READMEs handed to the guides. |

## Phase 0: Harness setup (discovery)
Goal: the harness runs end to end against pim.dev with one passing smoke case and an inventory that matches the merged spec.
Inputs: `reference/openapi-v3.json`, `reference/supplements/` (manifest.yaml defines merge order and the 5 overridden operations), `docs/brief.md`, `collection/.env` (filled by Marcos), `../fumadocs/scripts/api/lib/supplements.mjs` (read-only, as a reference for the merge rules).
Tasks:
1. Build the merged working spec: baseline plus the supplements per `manifest.yaml` (the 5 `bulk/products` operations take the supplement version; the 4 bulk-job and 7 accounts operations are added). Keep it outside `reference/`, which stays untouched; the output location is open question 1.
2. Derive a tag for every operation from its path resource (e.g. `products`, `product-categories`, `assets`, `bulk`, `accounts`; the probes `is_alive`, `is_ready` and `metrics` become `health`). Record the mapping in a small script so it is reproducible when a new spec arrives.
3. Run `python3 scripts/inventory.py <merged spec>` and review `ledger/tags.csv`: tag codes must be short and unique. Fix them before the first case exists.
4. Set `collection/opencollection.yml` and `collection/environments/sandbox.yml`: base URL `https://pim.dev.plytix.com/api/v3`, header `Authorization: Bearer {{process.env.API_KEY}}`.
5. Marcos has filled `collection/.env`. Confirm the PAT works with one `curl` to `GET /products` (the token is never printed).
6. Write the first version of `docs/config.md` from `../config/api-testing.config.md`: Dev host, PAT auth, 24-character hex ids, test-data naming prefix, cleanup rule. Check the older quirks list for what still applies (read-only).
7. Scaffold one smoke case (`GET` on the products list, `happy`) with `scaffold.py case` and run it through `scripts/run.sh`.
Outputs: merged spec and its build script, `ledger/operations.csv` and `ledger/tags.csv`, `docs/config.md`, collection config files, the smoke case with a saved `run pass` example.
Done when:
- [ ] Inventory count equals the merged spec's operation count (expected 194 = 183 + 11), proven by `python3 scripts/status.py` showing 194 operations.
- [ ] The smoke case passes through `scripts/run.sh tag:<code>` with a saved example.
- [ ] `python3 scripts/check.py` reports 0 errors.
- [ ] Tag codes reviewed, recorded in PROGRESS.md and approved by Marcos.
Out of scope: writing cases beyond the smoke case, editing `reference/`, anything outside `api-validation/`.

## Phase 3 priority order (detailed later)
1. **products** (about 36 operations): the core resource; the other groups hang off it, and many docs pages depend on it.
2. **bulk** (5 baseline plus 4 jobs, 9 in all): new in December, with the 202 response typed only in the supplement, so it most needs live verification.
3. **accounts** (7): new in December, small, and `auth-context` is the natural first call for developers.
4. **product-categories, product-families, product-attribute-definitions, product-attribute-groups**: setup data that products need; high documentation traffic.
5. **assets, asset-categories, asset-lists**
6. **product-relationship-types and product-relationships, product-lists**
7. **channels, connections, ecatalogs, pdf-catalogs, import-profiles**: lower traffic; confirm visibility with `../fumadocs/upstream/visibility.yaml` first.
8. **health**: three operations, quick last.

## Open questions
1. Where does the merged working spec live? The hooks make `reference/` read-only and `spec.py check` reads it, so the merged file and its build script need a home (for example `work/`) that `inventory.py` and `check.py` accept. Answered in Phase 0, task 1.
2. Does `spec.py check` and `/spec-update` still work with a merged spec, or does it compare only the baseline? Phase 0 verifies this.
3. Does the Dev PAT have permission for every group (accounts and memberships, bulk jobs, connections)? Unknown until Phase 3; a missing permission makes the case `blocked`, not a finding.
4. Which of the 183 operations are public? Phase 1 compares against `../fumadocs/upstream/visibility.yaml`; internal ones may be skipped or deprioritised.
5. Does the account have enough data to test pagination and search (products, assets)? Phase 3 creates its own fixtures if not.
6. Are the older Bruno findings in `../bruno-collection/` to be imported as known behaviors? Phase 1.
7. Is the bulk jobs API enabled for this account ("large clients only")? Phase 3, bulk session.
