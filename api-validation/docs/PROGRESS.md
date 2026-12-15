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
