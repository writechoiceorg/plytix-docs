# Progress log

One entry per finished phase: date, what was done, decisions made, `status.py` output at the end.

## Phase 0: Harness setup (2026-12-15)
Done:
- Working spec built by `scripts/build_spec.py`: baseline (Dec 3, 183 operations) plus supplements (5 bulk-product operations overridden, 4 bulk-job and 7 accounts operations added) = 194 operations, tagged by path resource into 19 tags. `scripts/lib/common.py` `find_spec()` locally patched to prefer `work/openapi-merged.json`.
- Tag codes shortened by hand in `ledger/tags.csv` and approved by Marcos.
- Auth: Dev PAT as Bearer; `base_url` is the host only (spec paths include `/api/v3`). `GET /products` returned 200.
- Smoke case PROD-GET-001 passes through `run.sh`. `docs/config.md` first version written.
- Not done: independent review (the results-reviewer agent was not loaded in the session).
Decisions: tags derived from path resource; supplements merged into one working spec.
Open: `spec.py check` compares against the merged spec, so supplement-only operations will show as removed after a new baseline (plan question 2). Non-login shells need the WSL Node on PATH before running `bru`.
Status at the end:
```
194 operations, 1 with cases, 1 cases
PROD 30 ops, 1 case, 1 pass
```

## Phase 1: Spec intake (2026-12-15)
Done:
- Scope cut to the 85 operations Plytix marks public (`docs/visibility.yaml`, snapshot of `fumadocs/upstream/visibility.yaml`). `scripts/build_spec.py` drops the other 109: 43 internal, 40 pending, 17 review, 8 removed, 1 on-hold. Ledger: 85 operations in 10 tags.
- `scripts/spec.py` (local change) compares a new baseline through the same merge and scope; `pull` replaces `reference/openapi-v3.json`, then rebuilds. `spec.py check` reports no change.
- Rate limits: none visible (12 back-to-back reads all 200, no rate-limit headers). PAT: ADMIN membership, no expiry information. Noted in `docs/config.md`.
- Earlier findings (September, old spec) NOT imported as known behaviors: listed per tag in `docs/earlier-findings.md` for re-verification in Phase 3. Departure from the plan, decided because the claims were never re-checked on the Dec 3 spec.
- Not done: independent review (results-reviewer agent not loaded in the session).
Scope for Phase 3, approved by Marcos 2026-12-15 (operations per tag): PROD 12, BULK 4, ACCT 5, PCAT 8, PFAM 12, PATT 8, PAGR 12, ASST 8, ACAT 8, ALST 8.
Order: PROD, BULK, ACCT, then PCAT, PFAM, PATT, PAGR, then ASST, ACAT, ALST.
Status at the end:
```
85 operations, 1 with cases, 1 cases
PROD 12 ops, 1 case, 1 pass
```

## Phase 2: Use-case intake (2026-12-15)
Done:
- Seven use cases written, registered and approved by Marcos on 2026-12-15: UC-001 product create/update/delete, UC-002 find products, UC-003 product categories, UC-004 families, attributes and groups, UC-005 upload and organise an asset, UC-006 bulk-update products and follow the job, UC-007 who am I.
- Every step maps to one of the 85 public operations. Plan correction: forward link routes and the single-job lookup are public (commit 203a8a1).
- Decision: flows run after the tags they use (Phase 4).
- Open questions carried into the use cases: SKU lookup, how to set an asset's category, PATCH on link routes, POST /product-families, job duration and failed-item shape.
- Not done: independent review (results-reviewer agent not loaded in the session).
Status at the end:
```
85 operations, 1 with cases, 1 cases
flows: 7 (7 not-tested), 7 approved
check: 0 errors, 1 warning (84 operations without cases)
```
