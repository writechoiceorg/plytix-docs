# Project config: Plytix

Facts about the API and the environment that every session may need. Keep it short: behavior differences go into findings and request `docs` fields, not here.

## Environments

| Name | Base URL | Notes |
| --- | --- | --- |
| sandbox (Plytix Dev) | `https://pim.dev.plytix.com` | Spec paths already start with `/api/v3`, so `base_url` is the host only. Rate limits: none visible. 12 back-to-back reads (2026-12-15) all returned 200 and the response carries no rate-limit headers (the older auth endpoint did). Resets: unknown. Never call production (`pim.plytix.com`). |

Working spec: `work/openapi-merged.json`, built by `python3 scripts/build_spec.py` from `reference/openapi-v3.json` (Dec 3, 2026) plus `reference/supplements/`. Tags are derived from the path resource, because the original spec tags everything `v3`. 194 operations in 19 tags.

## Authentication

- Method: personal access token (PAT) sent as `Authorization: Bearer <token>`. No token exchange. Confirmed 2026-12-15: `GET /api/v3/products` returns 200.
- Variables in `collection/.env`: `API_KEY` (the Dev PAT).
- Token lifetime and refresh: no expiry information is exposed. `GET /-/auth-context` shows nothing about expiry; it shows the PAT acts as an ADMIN membership. Older username and password tokens lasted 15 minutes. Treat a sudden 401 as expiry and ask Plytix for the PAT lifetime.
- Run `bru` from WSL with `export PATH=$HOME/.local/node/bin:$HOME/.local/npm-global/bin:$PATH`; a non-login shell otherwise finds the Windows `bru`, which fails.

## Resource ID prefixes

| Resource | Prefix | Example |
| --- | --- | --- |
| All V3 resources | none | 24-character hex ObjectId (per earlier testing; reconfirm per tag) |

## Fixtures (existing test data cases can reuse)

| Variable in sandbox.yml | What it is | State |
| --- | --- | --- |
| none yet | The Dev account already holds products (SKUs like `BAG-10157`). Do not modify or delete them. Tests create their own data and clean it up. | |

## Earlier findings

September findings on the old spec that still need re-verifying are in `docs/earlier-findings.md` (not loaded as known behaviors).

## Status gating (operations that need a resource in a given state)

| Operation | Needs | How to get there |
| --- | --- | --- |
| none known yet | | |

## Async and webhooks

Machine-readable settings live in `webhooks/config.yml`; this section is for people.

- No webhooks in the spec. Bulk operations return a job id (`202`); the job is read with the Bulk Jobs endpoints, so polling rather than webhooks.
- Where the webhook URL is registered: not applicable
- Relay in use: none

## Steps that need a browser or a person

None known.
