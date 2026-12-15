# Earlier findings to re-verify (in-scope operations only)

Source: `../bruno-collection/PLYTIX_FINDINGS.md` (September 2026, tested against the old 51-path spec, never re-checked against the Dec 3 spec). Numbers are that file's item numbers.

These are **not** in `ledger/known.csv`. A known behavior stops the same finding from being raised again, and an "incorrect" one stops the case from being re-run. Both are wrong for claims that may be stale. Each tag-tester session should check the items for its tag against the live API first. A behavior that still holds and that Plytix has confirmed can then be recorded with `ledger.py known` or `dismiss`.

Likely stale already: items on "undeclared PATCH/DELETE" (the Dec 3 spec declares those routes) and on declared status codes (201 vs 200). Check the spec before asserting them.

| Tag | Items to re-verify |
|---|---|
| PROD | 6 `_fields` not declared on list; 7 `_page`/`_page_size` only; 9 `_expand` rejected; 10 query-string filter dialect; 11 `category_ids` rejected, `categories` works; 12 `relationships` vs `product_relationships`; 13 SKU not accepted as identifier (422), highest docs impact; 14-15 `{path}` subpaths and undocumented raw fields; 17 `_fields` ignored on single GET; 35 attributes keyed by name; **36 `DELETE /products/{identifier}/{path}` deletes the whole product (data-loss hazard: test only on a product the test created)**; 37 duplicate SKU is 409; 39 and 56 static lists set via `static_list_ids`; 54 `product_level` mechanics |
| PCAT | 18 create status; 19 PATCH and DELETE (hard delete); 20 duplicate name is 422 |
| ACAT | 21 same pattern as PCAT |
| PAGR | 22 duplicate name is 409 |
| PATT | 23 formula attribute limit of 2 (account limit, so `blocked`, not a finding); 24 `HierarchyAttribute` returns 500; 25 `group_ids` on create has no visible effect; 26 duplicate name 409; **55 `CompletenessAttribute` returns 500 when it references real attributes** |
| ASST | 30 empty body needs `url` or `content`; 31 `category_ids` ignored on create; 32 DELETE; 33 mutating status codes; 34 `PATCH .../{path}` takes a raw value |
| ALST | 43 static lists membership as for products |
| PFAM | 45 read-only; matches spec |
| ACCT, BULK | none: both are new in December |
| Cross-cutting | 16 and 38: error shapes and the 422/409 split on duplicates; 3 rate limits (8 req/s on auth; per-account JWT limits) |

Not applicable (out of scope or other API version): items 1-5, 8, 27-29, 40-42 (lists and import profiles), 44, 47-53, 57-60 (channels, connections, e-catalogs, PDF catalogs, product lists).
