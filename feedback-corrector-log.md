# Feedback corrector run log

Record of every `feedback-corrector` run: the feedback received, what our sources said, what changed on the page, and the reply sent to David. One section per page, newest run first. Open questions for Plytix live in [`feedback-flags.md`](feedback-flags.md).

**Last updated:** 2026-12-07

## Index

| Page | Runs | Last run |
|---|---|---|
| [Overview](#overview) | 1 | 2026-10-13 |
| [The Plytix data model](#the-plytix-data-model) | 1 | 2026-10-13 |
| [Authentication and base URLs](#authentication-and-base-urls) | 1 | 2026-10-14 |
| [Endpoint mapping](#endpoint-mapping) | 1 | 2026-10-14 |
| [Sync your ERP](#sync-your-erp) | 1 | 2026-10-14 |
| [Export your full catalog](#export-your-full-catalog) | 2 | 2026-11-23 |
| [Audit product data quality with filters](#audit-product-data-quality-with-filters) | 1 | 2026-10-14 |
| [Build a marketplace-specific product feed](#build-a-marketplace-specific-product-feed) | 1 | 2026-10-14 |
| [Safely remove categories, assets, or relationships](#safely-remove-categories-assets-or-relationships) | 1 | 2026-10-14 |
| [Reconstruct parent/variant hierarchies](#reconstruct-parentvariant-hierarchies) | 1 | 2026-10-14 |
| [Bulk operations for large catalogs (internal draft)](#bulk-operations-for-large-catalogs-internal-draft) | 1 | 2026-10-14 |
| [Connect an AI assistant to the Plytix docs](#connect-an-ai-assistant-to-the-plytix-docs) | 1 | 2026-10-14 |
| [Not migrated and new in V3](#not-migrated-and-new-in-v3) | 1 | 2026-10-14 |
| [Migrating to V3](#migrating-to-v3) | 2 | 2026-12-04 |
| [Plytix MCP](#plytix-mcp) | 12 | 2026-12-07 |
| [Update and delete records](#update-and-delete-records) | 2 | 2026-12-07 |
| [Responses and updates](#responses-and-updates) | 2 | 2026-12-07 |
| [API V3 beta: answers to the December questions](#api-v3-beta-answers-to-the-december-questions-multi-page) | 1 | 2026-12-07 |

---

## Overview

**Page:** `fumadocs/content/docs/guides/overview.mdx` · **Page type:** Concept

### Run 2026-10-13

**Feedback from:** David, written review comment to Marcos ("Proposed changes" 1-2, "Suggested improvements" 3)
**Approved by the user:** all

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1a | Keep the Quickstart card's authentication wording general | Factual | Your path to integration, line 22 | Supported | Applied |
| F1b | Update the "next-page description" too | Factual | Not on this page (`guides/quickstart.mdx`, line 3) | Not applicable | Not changed |
| F2 | Make the V1/V2 and V3 scope explicit, link both references and the migration guide | Scope / structure | Your path to integration, lines 24-26 | Supported | Applied |
| F3 | Add The Plytix data model and an entry point to the integration guides | Scope | Your path to integration, lines 20-27 | Supported | Applied |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1a | Quickstart card now reads "Set up authentication and make your first authenticated request." | `materials/project-references/brief/Questions for the Plytix Dev Team.md` → AUTH-1: "for now we will keep using the same v1 auth until we develop v3 auth carefully" |
| F2 | Reference card retitled "V3 API reference"; new "API versions" section with a scope paragraph and cards for the V1/V2 API reference and Migrating to V3 | `fumadocs/content/docs/reference/meta.json`; `reference/index.mdx`; `guides/migrating-to-v3/index.mdx` |
| F3 | Added "The Plytix data model" and "Integration guides" (links to Sync your ERP) cards; the path is now a 2×2 grid | `fumadocs/content/docs/guides/meta.json`; `guides/data-model.mdx` |

#### Not changed

- **F1b:** the description is on `guides/quickstart.mdx`, whose whole body teaches the bearer-token flow. Handled in a separate Quickstart pass (FB-003).
- **Convention note:** David's "v1/v2" and "v3" were written as V1/V2 and V3 per `guideline.md`.

#### Flags

Added: FB-001, FB-002, FB-003 · Resolved: none (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- `guides/quickstart.mdx`: generalize the description and authentication wording.
- `index.mdx` (home): "API Reference" card links only to V3; "Legacy API (v1/v2)" breaks the V1/V2 naming rule.
- Integration Guides has no index page; consider adding one as the entry point.
- The Overview now links to pages still marked "Draft, blocked on flags" (Migrating to V3, V1/V2 reference).

#### Reply to David

```text
Thanks, David. I've updated the Overview:

- 1. Quickstart authentication wording: the Quickstart card now reads "Set up authentication and make your first authenticated request," with no mention of bearer tokens or a specific flow.
- 2. API version navigation: the reference card is now "V3 API reference," and a new "API versions" section explains that the portal covers V1/V2 and V3, with cards for the V1/V2 API reference and the Migrating to V3 guide.
- 3. Integration learning path: "Your path to integration" now includes cards for The Plytix data model and the integration guides, alongside the Quickstart and the V3 reference.
- The Quickstart's own description (point 1) lives on the Quickstart page, so I'll update it in a separate pass together with that page's authentication steps.

Open questions:
- Could you share notes from the October 8 call, so we can reference the authentication decision directly?
- Until the new V3 authentication model ships, should the Quickstart and the V3 Authentication page keep documenting the current API key and password exchange for a bearer token? And when will details of the new model be available?
```

---

## The Plytix data model

**Page:** `fumadocs/content/docs/guides/data-model.mdx` · **Page type:** Concept

### Run 2026-10-13

**Feedback from:** David, written review ("Required corrections", "Points requiring confirmation", "Suggested improvements")
**Approved by the user:** all (F3 excluded: the live finding contradicts it)

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1 | Four `product_level` values don't mean four nested levels | Factual | Product Families and variants, line 79 | Supported | Applied |
| F2 | `/product-family-models` and `*_attribute_labels` aren't in the OpenAPI; use `family_attributes` | Factual | Product Families and variants, line 92 | Supported | Applied |
| F3 | `_fields` works on `GET /products/{identifier}` | Factual | How related data comes back, line 148 | Contradicted by live finding (possibly stale) | Not changed |
| F4 | Make the product fields summary more precise | Factual / wording | Summary line 15; Products line 38 | Supported | Applied |
| F5 | Add a `_fields` example, arrays vs. objects, filters don't narrow expansion | Scope | How related data comes back, line 142 | Supported | Applied |
| F6 | Recheck "only the thumbnail can be assigned" | Factual | Summary line 18; Assets line 112 | Supported by spec, unconfirmed live | Applied |
| F7 | Say paths and conventions refer to V3 | Scope | Intro, line 10 | Supported | Applied |
| F8 | Separate configuring Formula/Completeness from writing their values | Factual / wording | Product Attributes, line 68 | Supported | Applied |
| F9 | Update the Quickstart description, as in the Overview feedback | Scope | Not on this page | Not applicable | Not changed |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1 | "A product's `product_level` field holds one of four values. `0` marks a standalone product outside any hierarchy, and `1` to `3` mark the three levels a hierarchy can have: parent, variant, and sub-variant." Enum table kept. | `openapi_pimv3_20261002 (Latest spec).json` → `ProductLevel`: "SINGLE (0): Individual product … SUB_VARIANT (3)" |
| F2 | Replaced the `/product-family-models` paragraph with family attributes (`attribute` plus `level` of `parent_level`, `variant_level`, or `no_level`), read through `GET /api/v3/product-families/{product_family_id}/attributes` or `_fields=family_attributes.*` | Spec → `ProductFamilyOutputDto.family_attributes`, `FamilyAttributeOutputDto.level` |
| F4 | Summary bullet: custom values in `attributes`; system fields, relationship fields, timestamps, and foreign keys at the top level. Products paragraph lists each group. | Spec → `ProductOutputDto`; October 8 PDF: "`_id` fields are exposed as they are foreign keys" |
| F5 | New paragraphs: to-many relations return arrays, to-one return objects; expansion isn't narrowed by filters; `http` example with `categories.name[intersects]=Backpacks&_fields=sku&_fields=categories&_fields=assets` | `_API V3 - 08_10_2026.pdf` → "to-many relations (`assets`) are returned as a list. to-one relations (`thumbnail`, `parent`) are returned as a single object"; status map: "regardless of filters in the call" |
| F6 | Summary and Assets section now separate uploading (`POST /api/v3/assets`), the thumbnail (`thumbnail_id`), and media/media gallery attributes; no dedicated link/unlink endpoint | Spec → `ProductUpdateInputDto`: "Assets are managed through media attributes."; `config/api-testing.config.md` → quirk #96 |
| F7 | Intro: "Paths, fields, and response conventions on this page refer to the V3 API." | Spec paths |
| F8 | Lead-in: "Two of those types hold values that Plytix calculates rather than values you set. You configure them on the attribute itself through `/api/v3/product-attributes` (the completeness rule or the formula), and Plytix calculates the result on each product:" | Spec → `FormulaAttributeCreateInputDto`, `CompletenessAttributeCreateInputDto`; config #30 |

#### Not changed

- **F3:** live finding quirk #24 (reconfirmed 2026-09-22) says `_fields` is ignored on single-resource `GET`; the 2026-10-02 spec and October 8 PDF say it's supported. Waiting on an `endpoint-tester` retest (FB-004).
- **F9:** belongs on `guides/quickstart.mdx`; added to FB-003.

#### Flags

Added: FB-004, FB-005, FB-006, FB-007 · Updated: FB-003 (F9 reference) · Resolved: none (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- `.claude/skills/writer/references/glossary.md`, Variant entry (line 303): still says "up to four levels".
- `guides/reconstructing-parent-variant-hierarchies.mdx`: check for the four-levels wording and `product-family-models`.
- `reference/v3/productfamilymodels/`: generated from the superseded spec; remove or regenerate depending on FB-005.
- Run `endpoint-tester` on `GET /api/v3/products/{id}?_fields=sku` (FB-004) and on a product `PATCH` that sets a media attribute (FB-006).

#### Reply to David

```text
Thanks, David. I've updated The Plytix data model:

- Product hierarchy: the page now says product_level 0 is a standalone product and 1 to 3 are parent, variant, and sub-variant. The enum table is unchanged.
- Family structure endpoint: replaced /product-family-models with family attributes (each with its level and attribute), read through GET /api/v3/product-families/{product_family_id}/attributes or _fields=family_attributes.*.
- Product fields summary: custom attribute values are now described as living in attributes, with system fields, relationship fields, timestamps, and foreign keys at the top level.
- Related-entity expansion: added a short _fields example, explained that to-many relations return arrays and to-one relations return objects, and noted that filters don't narrow the expanded collection.
- 6. Asset assignment: the page now separates uploading an asset, setting the thumbnail through thumbnail_id, and connecting other assets through media and media gallery attributes.
- V3 scope: the intro now says the paths and response conventions refer to the V3 API.
- Formula and Completeness: the page now separates configuring these attributes from the values Plytix calculates.
- Field selection on individual products: not changed yet. Our earlier tests found _fields ignored on GET /products/{id}, but they predate the new spec, so we'll retest before updating the page.
- Quickstart description: I'll handle it in the same Quickstart pass as your Overview feedback.

Open questions:
- Has /api/v3/product-family-models been retired, or is it only missing from the spec?
- What value does a media or media gallery attribute accept in a product PATCH (an asset ID, a list of IDs, or an object)? And do assets set that way show up in the product's assets field?
- If a product PATCH includes a value for a formula or completeness attribute, is it rejected, ignored, or stored?
- If our retest shows _fields is still ignored on single-product requests, should that be fixed in the API or dropped from the spec?
```

---

## Authentication and base URLs

**Page:** `fumadocs/content/docs/guides/migrating-to-v3/authentication-and-base-urls.mdx` · **Page type:** Reference

### Run 2026-10-14

**Feedback from:** David, written review ("Required changes" 1-5)
**Approved by the user:** all

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1a | Remove the shared-auth claim from the intro | Factual | Intro, line 8 | Supported | Applied |
| F1b | Remove the "Same" entries in the comparison table | Factual | Base URLs and paths, lines 16-18, 21 | Supported | Applied |
| F1c | Remove "credentials, roles, refresh logic carry over" | Factual | Lines 24, 28 | Supported | Applied |
| F2a | Complete V1/V2 section with base URL, prefixes, token endpoint, credentials, header | Scope | Lines 12-18 | Supported | Applied |
| F2b | Explain API credentials vs. bearer token | Scope | Not on page | Supported | Applied |
| F3 | Provisional V3 note with a placeholder link | Scope | Not on page | Supported | Applied |
| F4a | Point "Authentication" links to `/docs/reference/legacy/token-authentication` | Factual | Line 28, card line 38 | Supported | Applied |
| F4b | Don't send readers to the Quickstart for V1/V2 auth | Scope | Line 28 | Supported | Applied |
| F5a | Remove shared-flow wording from related-resource descriptions | Tone / wording | Lines 3, 32, 39 | Supported | Applied |
| F5b | Same wording elsewhere in the migration section | Scope | `index.mdx` | Not applicable | Follow-up |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1a | Intro rewritten: "V1/V2 share one authentication flow, and V3 is moving to a new token-based model whose details aren't published yet." | `Questions for the Plytix Dev Team.md` → AUTH-1: "we will implement a token generation with different access level" |
| F1b | Comparison table split into a V1/V2 section and a V3 section; "Same" rows removed; hidden FLAG comment now covers only the unconfirmed production V3 base URL | `config/api-testing.config.md` → quirk #103 |
| F1c | Deleted "Credentials, their roles, and token-refresh logic carry over unchanged…" and the "Token flow" section | AUTH-1 |
| F2a | New `## V1/V2 base URL and authentication` with a five-row table (base URL, path prefixes, token endpoint, credentials, header) | `openapi_pimv1.json` → `servers`, `components.securitySchemes.bearerAuth`, `/auth/api/get-token`; config → auth confirmed live on `/api/v1` |
| F2b | New `### API credentials and bearer tokens` with a comparison table and the 15-minute expiry and `401` behavior | V1 Postman collection → get-token description; config → token lifetime (JWT `exp − iat = 900s`) |
| F3 | New `## V3 base URL and authentication` with the V3 base URL and prefix, and an info callout: "V3 is moving to a new token-based authentication model, and its details aren't published yet." Placeholder link: `/docs/reference/v3/authentication` | AUTH-1 |
| F4a | Inline link and card now point to `/docs/reference/legacy/token-authentication` | `fumadocs/content/docs/reference/legacy/token-authentication.mdx` |
| F4b | Quickstart link removed | FB-003 |
| F5a | New description: "Reference for the V1/V2 base URL, token request, and bearer header, plus the V3 base URL while its new authentication model is pending."; lead-in "Now that you know how V1/V2 requests authenticate…"; card text "Request a V1/V2 bearer token, and see how long it lasts and the errors it can return." | `style-guide.md` → SEO and metadata, "Related articles" section |

#### Not changed

- **F5b:** belongs on `guides/migrating-to-v3/index.mdx` (lines 10, 52, 55-57, 229).

#### Flags

Added: none · Resolved: none · Updated: FB-002 (F1-F3 added) (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- `fumadocs/content/docs/guides/migrating-to-v3/index.mdx`: remove the shared-flow wording at lines 10, 52, 55-57, and 229 (F5b).
- `fumadocs/content/docs/reference/legacy/token-authentication.mdx`: remove "The flow is the same one V3 uses…" (line 9) and reconsider the Quickstart card.
- `fumadocs/content/docs/reference/v3/authentication.mdx`: replace with a pending notice or rewrite once the V3 model is published (FB-002).

#### Reply to David

```text
Thanks, David. I've updated the Authentication and base URLs page in the migration guide:

- 1. Removed the shared-authentication claims: the intro, the "Same" rows in the table, and the lines about credentials, roles, and refresh logic carrying over to V3.
- 2. Added a complete V1/V2 section with the base URL, both path prefixes, the token endpoint, the api_key and api_password credentials, and the bearer header. A new table explains how the API credentials differ from the bearer token.
- 3. Added a short V3 section with the base URL and a note that V3 is moving to a new token-based model. It links to /docs/reference/v3/authentication as a placeholder.
- 4. The Authentication link and card now point to /docs/reference/legacy/token-authentication, and the Quickstart link is gone.
- 5. Updated the page description and the related-resource card. The same shared-flow wording also appears on the Migrating to V3 overview page and the legacy Authentication page. I'll update those in a separate pass.

Open questions:
- In our tests, V3 still accepts the V1/V2 token today. Until the new model ships, should the docs tell V3 integrators to use it, or leave V3 authentication fully pending?
- Where will the V3 authentication details be published, so we can replace the placeholder link?
```

---

## Endpoint mapping

**Page:** `fumadocs/content/docs/guides/migrating-to-v3/endpoint-mapping.mdx` · **Page type:** Reference

### Run 2026-10-14

**Feedback from:** David, written review ("Required corrections" 1-6, "Other points to confirm" 7-8)
**Approved by the user:** all

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1a | Variant unlink must not map to product DELETE | Factual | Variants, line 39 | Supported (spec, not live) | Applied, flagged FB-022 |
| F1b | Distinguish create, link existing, unlink, delete | Scope | Variants, lines 33-40 | Supported | Applied |
| F2a | Keep relation reads scoped to one product | Factual | Products, lines 19, 22, 29 | Partly contradicted (single GET `_fields` ignored live) | Applied as filtered search; FB-004 |
| F2b | Explain response-shape difference | Scope | Line 29 | Supported | Applied, flagged FB-026 |
| F3 | Subcategory create needs `parent_id` (products and assets) | Factual | Categories, lines 112-124 | Supported | Applied |
| F4 | Family filter on `all_attributes`, check what's preserved | Factual | Product families, line 136 | Supported; system attributes unverifiable | Applied, flagged FB-025 |
| F5a | Recheck V1 `/unlink` method and `/product/` spelling | Factual | Product relationships, lines 53-54 | Contradicted (V1 sources disagree) | Not changed, flagged FB-023 |
| F5b | Related-product update payload and preservation | Factual | Line 53 | Payload supported; preservation unverifiable | Applied, flagged FB-024 |
| F5c | Remove one related product vs. delete the association | Factual | Lines 54-55 | Supported | Applied |
| F6a | Remove blanket `product_id`/`account_id` filter rule | Factual | Callout, lines 61-63 | Supported | Applied |
| F6b | Check account-wide endpoints against public scope | Question | Lines 58-59, 136 | Already aligned | No change |
| F7 | "No dedicated endpoint" vs. "unavailable" for assets | Terminology | Lines 20-21, 155-156 | Supported | Applied; FB-006 |
| F8a | Label V1 vs. V2 rows | Structure | Table headers | Supported | Applied |
| F8b | "No dedicated equivalent endpoint" wording | Terminology | Intro, rows | Preference | Applied as "No dedicated endpoint" |
| F8c | "Attribute from group: Not available" | Factual | Line 154 | Supported | Applied |
| F8d | Notes column | Structure | All tables | Supported | Applied |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1a | V1 variant unlink now maps to `PATCH /api/v3/products/{variant_id}` with `{"parent_id": null}`: "Unlinks the variant, which becomes a standalone product. This doesn't delete it." Hidden FLAG added. | `openapi_pimv3_20261002 (Latest spec).json` → `ProductUpdateInputDto.parent_id`; `openapi_pimv1.json` → `DELETE .../variant/{variant_id}` |
| F1b | Variants intro separates unlinking from deleting. New row: `POST /api/v1/products/{product_id}/variant/{variant_id}` → `PATCH /api/v3/products/{variant_id}` with `parent_id`. Create row notes family inheritance and the `422` on a different family. | `openapi_pimv1.json`; config quirks #82, #98 |
| F2a | Asset and category reads now use `GET /api/v3/products?sku=<sku>&_fields=assets` (and `categories`), with a scope note. Hidden FLAG added. | config quirks #24, #80 |
| F2b | Paragraph contrasting the filtered search (product with the relation expanded) with the per-relation subpaths (the relation alone), noting the subpaths returned empty arrays in testing | config quirks #16, #80, #91 |
| F3 | Product subcategory row: "Send the V1 path's `category_id` as `parent_id`…"; new `POST /api/v1/categories/file/{category_id}` → `POST /api/v3/asset-categories` row; `[PENDING]` marker and the old FLAG removed | `ProductCategoryCreateInputDto`, `AssetCategoryCreateInputDto`; `bruno-collection/03-Product-Categories/Create Product Category.bru` |
| F4 | `all_attributes` → `GET /api/v3/family-attributes?product_family_id=<product_family_id>`, with notes on scope, `level`, `_fields=attribute`, and system attributes | `FamilyAttributeOutputDto`; config quirk #74 |
| F5b | Relationship rows split into V1 and V2, with V3 payloads. Assign row now uses the live-tested `POST /api/v3/products/{product_id}/relationships`. Caveat added: send every related product you want to keep. | `bruno-collection/17-Product-Relationships/` |
| F5c | V1 `/unlink` and V2 `DELETE` → "No dedicated endpoint"; new V3 `DELETE` row: "Removes the whole association…" | `openapi_pimv1.json` request bodies; `Manage Product Relationship Link.bru` |
| F6a | Callout is now `info`, titled "Narrow the account-wide association endpoints", and recommends `product_id` / `product_family_id` | config quirk #112 |
| F7 | Asset rows: "No dedicated endpoint", noting media and media gallery attributes and `thumbnail_id`, with "keep this call on V1 for now" | `ProductUpdateInputDto` description; config quirk #107 |
| F8a | Column headers changed to V1; sentences under Products and Variants say which rows have V2 counterparts; relationship rows name their version | `openapi_pimv1.json` paths |
| F8b | Intro defines "No V3 equivalent" vs. "No dedicated endpoint" | `style-guide.md` |
| F8c | Linking table: V1 adds or removes group members through `attribute_labels` on `PATCH /api/v1/attribute-groups/product/{attribute_group_id}` | `openapi_pimv1.json` → `PATCH /api/v1/attribute-groups/product/{attribute_group_id}` |
| F8d | Notes column on every resource table: search body to query parameters, `data` as an object on single GET, `{"id": ...}` link body, `name`-only PATCH on relationships and groups, `label` not patchable, no `attribute_labels` on group create, `url`/`content` and `filename`/`alt_text` on assets | config quirks #60, #66, #91, #104, #105, #108 |

#### Not changed

- **F5a:** the V1 Postman request definitions match the page; only the collection's overview table differs. Waiting on Plytix (FB-023).
- **F6b:** already aligned. All three endpoints are Public in `endpoint-reviews/Plytix API v3 - endpoint review (2026-09-25).xlsx`.

#### Flags

Added: FB-022, FB-023, FB-024, FB-025, FB-026 · Resolved: none · Updated: FB-004, FB-006, FB-008 (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- `guides/migrating-to-v3/index.mdx`: lines 33, 34, 41, 218.
- `guides/migrating-to-v3/not-migrated-and-new-in-v3.mdx`: lines 17, 34, 40.
- `.claude/skills/writer/references/information-architecture.md`: line 133 (variant endpoints).
- V1 `POST /api/v1/product_families/{product_family_id}/all_attributes/edit` has no row.
- `endpoint-tester` runs listed in `feedback-flags.md` under Endpoint mapping.

#### Reply to David

```text
Thanks, David. I've updated the Endpoint mapping page:

- 1. The V1 variant unlink now maps to PATCH /api/v3/products/{variant_id} with {"parent_id": null}, not to a product DELETE. The Variants section now separates creating a variant, linking an existing product (that row was missing), unlinking, and deleting.
- 2. The asset and category reads now use a product search filtered by SKU (GET /api/v3/products?sku=<sku>&_fields=assets), and a new paragraph explains how that response differs from the relation subpaths. I didn't use GET /api/v3/products/{identifier}?_fields=..., because _fields is ignored on the single-product GET in our tests.
- 3. The product subcategory row now shows the V1 category_id sent as parent_id, and I added the matching asset subcategory row.
- 4. all_attributes now maps to GET /api/v3/family-attributes?product_family_id=<id>, with notes on scope, level, and expanding the attribute definition.
- 5. Relationship rows are split by version, each with its payload. V1 unlink and V2 DELETE, which remove only the listed products, now say "No dedicated endpoint", and V3's DELETE has its own row as a whole-association removal. I haven't changed the /unlink method or the /product/ path yet: the Postman request definitions match the table, but the collection's overview table doesn't (question below).
- 6. The callout no longer asks for account_id or a filter on every call. It now suggests product_id or product_family_id to narrow results. All three endpoints are marked Public in the endpoint review, so they stay on the page.
- 7. Asset assignment rows now say "No dedicated endpoint", mention media and media gallery attributes, and still suggest V1 until that workflow is confirmed.
- 8. Product and variant sections now say which rows also exist on V2, the intro defines "No V3 equivalent" and "No dedicated endpoint", "Attribute from group" now shows the V1 attribute_labels PATCH, and every resource table has a Notes column.

Open questions:
- When a variant is detached with "parent_id": null, what happens to the attribute values it inherited from the parent?
- Does the V1 /unlink endpoint take POST or PATCH, and is the related-product path /product/{id} or /products/{id}? Which document should we treat as the definitive V1 reference?
- Does a V3 relationship PATCH merge related_products or replace the list, and how should a client remove one related product while keeping the others?
- Does family-attributes include system attributes, as V1 all_attributes does?
- Are the /products/{id}/assets and /products/{id}/categories subpaths meant to return linked records? They came back empty in our tests.
- Could you share the October 13 OpenAPI? Our checks used the October 2 spec.
```

---

## Sync your ERP

**Page:** `fumadocs/content/docs/guides/syncing-your-erp-with-plytix.mdx` · **Page type:** How-to

### Run 2026-10-14

**Feedback from:** David, written review ("Required changes" 1-6, "Recommended additions" 7-8, plus notes on deletions, bracket encoding, and import vs. incremental)
**Approved by the user:** all

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1 | No key/password exchange or 15-minute lifetime as the V3 flow | Factual | Prerequisites; step 1 | Supported | Applied; FB-002 |
| F2 | Explicit checkpoint strategy | Scope | Step 4, line 56 | Supported; filter details unverifiable | Applied, flagged FB-027 |
| F3 | Complete the Plytix-to-ERP flow | Scope | Step 4 | Supported | Applied |
| F4 | Request relations explicitly with `_fields` | Factual | Step 3, line 44 | Supported (single GET ignores `_fields`) | Applied on search; FB-004 |
| F5a | Evidence for partial-map deletion | Factual | Callout, accordion | Supported (live) | Applied (links to the before/after example) |
| F5b | Verify the single-attribute PATCH | Factual | Step 5 | Unverifiable for a number body | Applied with hidden FLAG; FB-020 |
| F5c | Concurrency risk of read-merge-write | Factual | Callout, accordion | Supported | Applied |
| F6a | `id` optional, consistently | Structure | Lines 16, 35 | Supported | Applied |
| F6b | URL-encoded SKU addressing | Factual | Lines 35, 123 | Supported (live) | Applied |
| F6c | Keep create-object vs. search-array | Factual | Line 94 | Already aligned | No change |
| F6d | Don't guarantee unset fields are omitted | Factual | Line 92 | Supported | Applied |
| F6e | `204` confirms; read-back optional | Factual | Line 79, step 7 | Supported | Applied |
| F7a-c | Ownership, attribute existence and types, compare before write | Scope | Not on page | Supported | Applied |
| F8a-c | Rate limits, transient failures, partial runs, retries, `409` reconcile | Scope | Accordion line 120 | Supported; `429` unverifiable | Applied, flagged FB-028 |
| F8d | Archives and deletions | Scope | Not on page | Supported | Applied; FB-027 |
| F9 | Bracket encoding | Factual | curl examples | Already aligned | No change |
| F10 | Initial import vs. incremental | Structure | Procedure | Supported | Applied |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1 | Step 1 of "Run the initial import": "How you get a token depends on the API version." V1/V2 links to the legacy Authentication page; V3 is pending and links to Authentication and base URLs. The prerequisite no longer names the exchange. | FB-002; `guides/migrating-to-v3/authentication-and-base-urls.mdx` |
| F2 | "Pull changes from Plytix": UTC run boundary, window `modified[gte]=<checkpoint minus overlap>` to `modified[lt]=<boundary>`, dedupe by `id`, and "Only after every page and every product in the window succeeds, save this run's boundary as the new checkpoint." Hidden FLAG updated. | `ProductOutputDto.modified`; `searching-and-pagination.mdx` line 42 |
| F3 | Pull query selects `id`, `sku`, `status`, `attributes`, `modified`; step 4 applies the Plytix-owned fields that differ | `exporting-your-full-catalog.mdx` (`_fields=attributes` live) |
| F4 | Import step 3: "Relations such as `categories` and `product_relationships` are returned only when you name them"; the single-GET read step is removed | Spec `ProductOutputDto.categories` / `product_relationships`; `Get Product by ID.bru` |
| F5a, F5c | Callout links to `responses-and-updates#how-patch-treats-the-attributes-map` and adds: "V3 has no conditional write, so a change another user makes between your read and your write is overwritten." | Quirk #85; `responses-and-updates.mdx` line 131 |
| F5b | Hidden FLAG: number body untested on the attribute path | Quirk #87; FB-020 |
| F6a, F6b | `id` optional in prerequisites, import step 4, and the 404 accordion; "V3 accepts it as `{identifier}` in a path, URL-encoded" | Quirk #86 |
| F6d | "Don't rely on fields you didn't set being absent from the response, because they can also come back as `null`." | `ProductCreateOutputDto` (nullable fields) |
| F6e | "A `204` means the update succeeded. Read the product back only when your integration needs the resulting values." Old step 7 removed. | Quirk #56 context |
| F7a-c | New section "Decide who owns each field" (ownership table, loop explanation); prerequisite for `price` (decimal) and `stock` (integer); push step 1 "Compare before you write"; new accordion "The same products come back on every run" | Design guidance; spec attribute types |
| F8a-c | New section "Recover from failed runs" (rate limits, transient failures, retried writes, partial runs, expired tokens); create step and `409` accordion now reconcile by SKU | Quirks #33, #102 |
| F8d | New section "Propagate archives and deletions": archived via the pull, deleted via a nightly ID reconciliation, ERP removals as archive or delete | `ProductStatus` enum; webhooks guide |
| F10 | Separate section "Run the initial import" that seeds the first checkpoint | `style-guide.md` → "Split when a guide covers more than one task" |

#### Not changed

- **F6c:** already aligned.
- **F9:** already aligned. The examples use `curl -G --data-urlencode`, which encodes brackets as `filtering-query-syntax.mdx` recommends.

#### Flags

Added: FB-027, FB-028 · Resolved: none · Updated: FB-002, FB-004, FB-008, FB-020 (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- `guides/bulk-operations-for-large-catalogs.mdx` line 67: "treat that response as success" on a `409`.
- `.claude/skills/writer/references/style-guide.md`: access-token rule still cites the 15-minute expiry.
- `guides/quickstart.mdx`, `reference/v3/authentication.mdx`: V3 auth wording (FB-002, FB-003).

#### Reply to David

```text
Thanks, David. I've updated the Sync your ERP guide:

- 1. The token step now says it depends on the API version: V1/V2 links to the legacy Authentication page, and V3 says the new token-based model is still pending. The key/password exchange and 15-minute lifetime are no longer presented as the V3 flow.
- 2. The incremental run now records a UTC run boundary, reads modified[gte] (checkpoint minus an overlap) to modified[lt] (the boundary), dedupes by ID, and saves the boundary as the new checkpoint only after every page and product succeeds.
- 3. The incremental query now selects the fields you apply (status, attributes, modified), and a step applies the changed Plytix-owned fields in the ERP.
- 4. Categories and product relationships are now described as returned only when requested with _fields. I put them on the search request, because in our tests _fields is ignored on the single-product GET.
- 5. The partial attributes map warning now links to the before/after example on the Responses and updates page, and explains the concurrent-update risk of read-merge-write. The single-attribute PATCH is confirmed with a text value; a number value is still untested, so I've left a note for us to retest.
- 6. The Plytix ID is now optional everywhere, with URL-encoded SKU addressing as the alternative. The create response no longer promises unset fields are omitted, and a 204 is treated as success, with read-back only when the values are needed.
- 7. A new section assigns an owner and direction to each field, the prerequisites call out price and stock as example attributes that must exist with decimal and integer types, and every write is compared first so the integration's own updates don't loop.
- 8. A new section covers rate limits, transient failures, partial runs, and safe retries. A 409 on create is now reconciled by looking up the SKU rather than repeating the POST. Another new section covers archives and deletions, using a nightly ID reconciliation to catch deleted products.
- Bracket encoding already matched the filtering reference (the examples use --data-urlencode), and the guide now separates the initial import from the scheduled runs.

Open questions:
- Can a search combine modified[gte] and modified[lt], and which timestamp formats does a filter value accept?
- Does modified change after a single-attribute PATCH, and when a product is archived?
- Is there any way to list products deleted since a given time?
- Are the token's rate limits enforced on production V3, and what does a 429 response look like?
- Could you share the October 13 OpenAPI? Our checks used the October 2 spec.
```

---

## Export your full catalog

**Page:** `fumadocs/content/docs/guides/exporting-your-full-catalog.mdx` · **Page type:** How-to

### Run 2026-11-23

**Feedback from:** David, written answers to our eight open questions (Microsoft Copilot; Umami; decimal attributes, DEC-1; migration scope, MIG-1; error bodies, ERR-1; pagination, OAS-7; asset files, ASSET-25; account lookup, EXP-1). Logged here because most items land on this page; A1 and A2 touch the MCP Quickstart and the site setup files, A3 to A5 the V3 reference and the migration pages, A7 the data model, feed guide, and asset overlay.
**Approved by the user:** all (A2a, A3, A4a, A5a-c, A6, A7, A8). A2b (an `/api/send` rewrite) not requested; A4b held as contradicted.

Live retest wasn't possible: the Dev API key exchange (`auth.dev.plytix.com`) now returns `401`, and the Dev `openapi.json` needs credentials. Plytix's Dev results are recorded as dated findings.

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| A1 | Keep Copilot Studio; show how to publish to Microsoft 365 Copilot and Teams | Scope | `mcp/quickstart.mdx`, Microsoft Copilot tab | Already aligned | No change |
| A2 | Umami Cloud script URL, website ID, `data-host-url`; keep in the next deploy | Config | `app/layout.tsx`, `.env.production`, `UMAMI-SETUP.md`, `.env.example`, `README.md` | Supported; `/api/send` caveat | Applied (A2a), FB-067 |
| A3 | Decimal: number `204`, string `422` | Factual | `reference/v3/updates-and-deletes.mdx` line 82; ERP guide FLAG | Supported (newer live test) | Applied |
| A4a | Keep `/filters/*` on V1 to discover fields and operators | Scope | `endpoint-mapping.mdx` lines 164-165; `migrating-to-v3/index.mdx` line 41; `not-migrated-and-new-in-v3.mdx` line 24 | Supported | Applied |
| A4b | Use `/api/v3/product-attribute-definitions` in the mapping | Factual | `endpoint-mapping.mdx` lines 112-116 | Contradicted (2026-10-19 spec, our live tests) | Not changed, FB-065 |
| A4c | Keep `all_attributes/edit` on V1 | Scope | `endpoint-mapping.mdx` line 153 | Already aligned | Scope FLAG replaced |
| A5a | `401` body `{"detail":"Unauthorized"}`, Dev and production | Factual | `reference/v3/errors-status-codes.mdx` | Supported | Applied |
| A5b | Captured `403` body | Factual | `errors-status-codes.mdx`; `reference/v3/authentication.mdx` `403` accordion | Supported | Applied |
| A5c | V1 `429` has `Retry-After: 10`; V3 `429` unverified; honor `Retry-After`, else bounded backoff | Factual | `reference/v1-v2/rate-limits.mdx`; exporter retry bullet | Supported (V1); V3 part already aligned | Applied (V1), FB-028 updated |
| A6 | Last page can keep `next_page`; extra empty page; keep the null safeguard | Factual | `reference/v3/pagination.mdx` table; export guide step 2 | Supported; the table said the opposite | Applied |
| A7 | V3 lookup and search return `url`; same as V1; downloads without a token | Factual | export guide, Download the asset files; `data-model.mdx` line 118; feeds guide line 153; asset overlay | Supported; spec lacks `url` | Applied, FB-030 resolved, FB-066 |
| A8 | No V3 account lookup; check a known product's SKU and ID | Scope | export guide script and "Matching settings" | Supported | Applied |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| A2a | `app/layout.tsx` renders `data-host-url` from new `NEXT_PUBLIC_UMAMI_HOST_URL` (omitted when unset). New `fumadocs/.env.production` with `NEXT_PUBLIC_UMAMI_SRC=https://cloud.umami.is/script.js`, `NEXT_PUBLIC_UMAMI_WEBSITE_ID=04bcf1a3-81f2-4814-af19-d7aa2a2cbd9c`, `NEXT_PUBLIC_UMAMI_HOST_URL=https://docs.plytix.com`, loaded by every `next build`. `UMAMI-SETUP.md`: "Current configuration" section with the snippet, the values table, and the open `/api/send` question; env-var steps now point at `.env.production`; preview builds can turn it off with `NEXT_PUBLIC_UMAMI_WEBSITE_ID= npm run cf:preview` (checked in `@next/env`: a defined shell var, even empty, wins over the file). `.env.example` and `README.md` updated. | David, 2026-11-23 |
| A3 | "Sending the number as a quoted string, `"34.99"`, returns `422` with `Attribute 'price' is a DecimalAttribute: its value must be a number.`" ERP guide: DEC-1 FLAG removed. | David, Dev retest 2026-11-23 |
| A4a | Endpoint mapping: `/filters/product` and `/filters/asset` rows read "Keep on V1 to discover the fields and operators you can filter on." Migrating to V3: "No equivalent. Keep these calls on V1 to discover the available fields and operators." Not migrated: status "Legacy only", "Keep on V1 to discover the available fields and operators." The attribute-definitions context stays. Endpoint mapping's NEW-006 FLAG replaced by one on FB-065. | David, 2026-11-23 (all three `200` on Dev) |
| A5a | Errors and status codes: "A request without a valid access token fails with `401`, and the body is a single `detail` string" + `{"detail": "Unauthorized"}` example. | David, 2026-11-23 |
| A5b | Errors and status codes: `403` example with `Forbidden` / `None of the scopes pim:products:read granted`, "The error's `description` names the missing permission", link to Authentication. Authentication `403` accordion: "The error's `description` names the permission the token is missing, such as `pim:products:read` in `"None of the scopes pim:products:read granted"`." | David, 2026-11-23 |
| A5c | V1/V2 Rate limits: "A `429` response includes a `Retry-After` header with the number of seconds to wait, such as `Retry-After: 10`. Wait at least that long before you retry." | David, V1 test 2026-11-23 |
| A6 | Pagination table, last page: "`previous_page` only, though the last page with results can still include `next_page`", plus "When the last page with results still includes `next_page`, following it returns `200` with `"data": []` and only `previous_page`. That empty page is the end of the results, so a loop that follows `next_page` until the key is gone can make one extra request." Export guide step 2: same point with a JSON example of the empty page. | David, Dev test 2026-11-23 |
| A7 | Export guide: "Download the asset files" rewritten for V3 (`GET /api/v3/assets/<asset_id>`, `data.url`; Search assets for many; download without `Authorization`; same rate limits; V1 returns the same IDs and `url`); step 3's "V3 asset records don't include a download URL" removed; STG-047 FLAG replaced by an FB-066 FLAG. Data model: "its `url` is the address of the file, which you can download without your access token." Feed guide: read each asset's `url` with Get an asset or Search assets. Overlay: `url` added to `AssetOutputDto` (`schemas/assets.yaml`, schema-level target), Get an asset and Search assets descriptions and both examples carry `url` in the V1 file-URL format. | David, Dev test 2026-11-23 |
| A8 | Script: `EXPORT_LABEL` replaced by `KNOWN_PRODUCT_ID` / `KNOWN_PRODUCT_SKU`; new `check_account()` requests `GET {BASE_URL}/<id>?_fields=sku` before every run, fresh or resumed, and before anything is saved; a `404` stops with "isn't in this account", a different SKU stops with both values; `fetch()` takes a `not_found` message; the fingerprint holds `KNOWN_PRODUCT_ID` (not the SKU, so a renamed SKU can be updated and resumed). New "Matching account" bullet; "Matching settings" and "Credential safety" bullets updated. | David, 2026-11-23 |

Checks: `npm run api:build` passes (the first try failed on a `.properties` target, fixed by targeting the schema); `npm run api:test` 12/12; `npm run build` passes; `npm run api:check` fails only until the regenerated files are committed. `npm run test:code-samples`: 24/26, and the same 2 shell-quoting tests fail with these changes stashed, so they predate this run. Export script: 10 offline tests against a simulated API (extra empty page, no extra page, unknown product, SKU mismatch, resume after a stop with the wrong and then the right account, changed known product refused, changed SKU resumed, `Retry-After: 10` honored, missing `pagination`, generic `404`). No em dashes, banned words, or lowercase version names in the added prose.

#### Not changed

- **A1:** the Microsoft Copilot tab already covers Copilot Studio and publishing to Microsoft 365 Copilot and Teams.
- **A4b:** the 2026-10-19 spec declares `/api/v3/product-attributes` and its item routes, our live tests used it, and the reference is built on it. Changing only the mapping would point readers at an undocumented path (FB-065, ATTR-30).
- **A4c:** already aligned.
- **A5c (V3):** the exporter already honors `Retry-After` when present and backs off within bounds.

#### Flags

Added: FB-065, FB-066, FB-067 · Resolved: FB-030 · Updated: FB-020 (decimal), FB-028 (`429`) (details in [`feedback-flags.md`](feedback-flags.md)). `overlays/QUESTIONS.md`: answers recorded for DEC-1, MIG-1, EXP-1, ERR-1; updates on OAS-7 and ASSET-25; new ATTR-30.

#### Follow-ups on other pages

- `reference/v3/errors-status-codes.mdx`: the `404` example uses `NOT_FOUND` and says a `422` uses a `detail` array, but live captures use `NotFoundError` and the `data`/`errors` envelope (`InputDTOValidationError`, and Plytix's decimal `422`). Not part of this feedback.
- When Plytix confirms FB-065, rename the attribute paths across the reference (overlays), the mapping, and the five guides that use `GET /api/v3/product-attributes`.
- When Plytix sends the V3 `429` capture, add it to the spec overlay and the V3 Rate limits page.
- Before the docs.plytix.com cutover, settle FB-067 (forward `/api/send` to Umami Cloud, or drop `data-host-url`).
- Commit the regenerated `openapi.json`, `baseline.lock.json`, and the two asset reference pages with the overlay change, so `api:check` passes.

#### Reply to David

```text
Thanks, David. Here's where each answer landed:

1. Microsoft Copilot: no change needed. Connect your AI assistant already covers Copilot Studio, plus the steps to make the agent available in Microsoft 365 Copilot and Teams.
2. Umami: the script URL, website ID, and data-host-url are now part of every build, so the next deploy keeps them.
3. Decimal attributes: the examples keep the number, and Update and delete records now quotes the 422 message you get for a string.
4. Migration: the /filters/* rows now say to keep those calls on V1 to discover fields and operators, and all_attributes/edit stays on V1. We haven't changed the product attributes path yet, see the first question below.
5. Errors: Errors and status codes now shows the 401 body and your captured 403 body, and the Authentication page explains that the 403 description names the missing permission. V1/V2 Rate limits now says a 429 includes Retry-After, such as 10 seconds. The export script already honors Retry-After when it's there and backs off within limits when it isn't.
6. Pagination: the Pagination page and Export your full catalog now show that the last page can still include next_page, which leads to an empty page with only previous_page. The export keeps the check for a missing or null pagination object.
7. Asset files: Export your full catalog now downloads files through V3: read url from Get an asset or Search assets, then download it without the token. The asset reference pages, the data model, and the marketplace feed guide mention url too.
8. Account check: the export script now reads a known product by ID before every run, fresh or resumed, and stops if the product is missing or its SKU doesn't match.

Open questions
- Product attributes: the latest spec we have (19 October) and our earlier tests use /api/v3/product-attributes, and every reference page is built on it. Is /api/v3/product-attribute-definitions a rename that will reach production and the spec? Do the other routes (/{identifier}, /{identifier}/{path}, /groups) move too? Could you send the updated spec?
- Asset url: the spec's asset schema doesn't include url yet. Will it be added? Is it a permanent address, or does it expire? And do a product's expanded assets include it?
- Umami: data-host-url sends pageviews to docs.plytix.com/api/send. How does the live portal handle that path today? This site will need the same forwarding once it serves docs.plytix.com. Should staging builds stop sending pageviews?
```

### Run 2026-10-14

**Feedback from:** David, written review ("Required changes": ordering and catalog changes, pagination termination, HTTPS guidance, field selection and discovery, asset metadata versus file backup, marketplace guide links; "Suggested improvement": export loop, page size, full-catalog scope), using the October 13 OpenAPI
**Approved by the user:** all (F1-F7, F9-F16; F8 not proposed, X1 not approved)

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1 | Add `_sort_by=id` and include `id` in the fields | Factual | Export the catalog page by page, step 1 | Supported | Applied |
| F2 | Explain that page-based traversal can skip or repeat records | Factual | Step 2 | Supported | Applied |
| F3 | Add keyset paging as a separate strategy, not a snapshot | Factual / Scope | New section | Supported | Applied |
| F4 | Continue only while `next_page` holds a usable URL | Factual | Step 2 | Supported | Applied |
| F5 | Make the sample next-page URL keep all parameters, or mark it as shortened | Factual | Step 2 | Supported | Applied |
| F6 | Describe `http` links as an issue to resolve, not an API convention | Factual | Step 2 callout | Supported | Applied |
| F7 | Remove `--location-trusted` and auth-header forwarding | Factual | Step 2 callout | Supported | Applied |
| F8 | Remove "`_fields` is ignored on single-product GETs" | Factual | Troubleshooting, third accordion | Contradicted | Not changed |
| F9 | A single response isn't an inventory; use the schemas and attribute definitions | Factual | Troubleshooting, first accordion | Supported | Applied |
| F10 | Tell unset values apart from invalid field requests | Factual | Troubleshooting, first accordion | Supported | Applied |
| F11 | Expanded assets are metadata, not files | Factual | Intro, description, step 3 | Supported | Applied |
| F12 | `path` isn't a confirmed download URL; the export isn't a full backup | Factual | Intro, step 3 | Supported (`path` usage unverifiable) | Applied |
| F13 | Update or remove the marketplace guide links | Scope | Step 4, Related articles | Supported | Applied |
| F14 | Add an export-loop example | Scope | New section | Supported | Applied |
| F15 | Explain the page-size tradeoff | Scope | Step 1 | Supported | Applied |
| F16 | Define what "full catalog" means | Scope | Intro | Supported | Applied |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1 | Step 1 and step 4 requests add `_fields=id` and `_sort_by=id`; new paragraph: "Always set `_sort_by`. V3 has no default sort order…" | `API V3 - status map (08_10_2026).md` → "there is no default sort"; spec `GET /api/v3/products` → `_sort_by` |
| F2 | Step 2 adds "Page numbers don't freeze the catalog… One product can then be skipped or repeated at a page boundary." with a link to keyset paging | `_API V3 - 08_10_2026.pdf`, p. 10 → "the records after it shift by one position. That can skip or repeat one record at a page boundary" |
| F3 | New H2 "Export by ID instead of page number": three steps (`_page=1`, `_sort_by=id`, `id[gt]=<last_id>`, don't follow `next_page`) and a closing note that it isn't a snapshot | `_API V3 - 08_10_2026.pdf`, p. 10 → "use keyset paging on `id`: keep `_page=1`, sort by `id`, and pass the last id received as `id[gt]`" |
| F4 | "Continue while `next_page` holds a URL you can request, and stop when it's missing, `null`, or empty." | Spec → `Pagination.next_page` `string \| null`; `config/api-testing.config.md` → quirk #91 |
| F5 | Sample link now `…?_fields=id&_fields=sku&...&_sort_by=id&_page_size=100&_page=2`, introduced as "The link above is shortened." | `config/api-testing.config.md` → quirk #8 (link carries params forward) |
| F6 | Callout retitled "Rewrite http links to https before you request them"; adds "This is a link-generation issue to be fixed, not a convention of the API" and "use it unchanged when it already starts with `https://`" | `config/api-testing.config.md` → quirks #92, #115 |
| F7 | Removed `curl --location-trusted`; adds "Don't work around it by letting your client forward the `Authorization` header across every redirect…" | David's feedback; no source requires the workaround |
| F9, F10 | First accordion retitled "A field you asked for with `_fields` is missing from the response"; separates a misspelled name (missing on every product, sometimes `400`, sometimes silent) from an unset value (missing on some products, absent from `attributes` or `null`); links the Get a product schema and `GET /api/v3/product-attributes` | `config/api-testing.config.md` → quirks #12, #13, #100; spec → `ProductOutputDto` |
| F11, F12 | Description and intro now say "asset metadata"; step 3 renamed "Read categories and asset metadata directly from each product.", sample shows `filename`, `file_size`, `path: "public_files/pim/assets/..."`; adds "`path` is where Plytix stores the file, not a download URL…" | Spec → `AssetOutputDto.path`; `bruno-collection/02-Products-v3/List Products.bru` |
| F13 | Step 4 now links Filtering and query syntax; the Related articles card is now "Sync your ERP" (`RefreshCw`) | `endpoint-reviews/Plytix API v3 - endpoint visibility.xlsx` → `/api/v3/channels`: Internal |
| F14 | New H2 "Keep a long export resumable": `export_catalog.py` (append to `products.jsonl`, next-URL checkpoint, five bounded retries on timeouts/`429`/`5xx`, 0.5 s pacing) plus a four-bullet explanation | `fumadocs/content/docs/reference/v3/rate-limits.mdx` (20 per 10 seconds); quirks #91, #92 |
| F15 | Step 1: "A bigger page means fewer requests, but each response is larger… The examples use 100; adjust from there." | Spec → `_page_size` maximum 1000, default 25 |
| F16 | Intro: "Here, full catalog means every product your request selects, with the fields you name. It doesn't include other Plytix resources… or the asset files themselves…" | David's feedback |

#### Not changed

- **F8:** contradicted by our live test (`config/api-testing.config.md` → quirk #24, last confirmed 2026-09-22: "`_fields` is ignored on single-resource `GET /{resource}/{id}`"). Kept until the retest, matching the Data model page (FB-004).
- **X1 (not from David):** the intro and prerequisites still present the V3 bearer token and 15-minute expiry as settled (FB-002). Offered, not approved.

#### Flags

Added: FB-029, FB-030 · Resolved: FB-011 · Updated: FB-004 (F8), FB-008 (October 13 OpenAPI), FB-012 (F6), FB-028 (F14) (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- `guides/building-marketplace-specific-product-feeds.mdx`, the Channels and PIM product lists reference pages, and `information-architecture.md` line 129: rewrite or remove, since the visibility sheet marks Channels Internal.
- `guides/migrating-to-v3/searching-and-pagination.mdx` (line 42): can now cite keyset paging.
- `guides/syncing-your-erp-with-plytix.mdx` (line 56) and `reference/v3/pagination.mdx` (line 14): align the `next_page` stop condition.
- Run `endpoint-tester` on `_sort_by=id` with `id[gt]` (FB-029) and on `GET /products/{id}?_fields=sku` (FB-004).

#### Reply to David

```text
Thanks, David. I've updated Export your full catalog:

- Ordering and catalog changes: the requests now sort by id and include id in the fields. The page explains that page numbers can skip or repeat a product when the catalog changes mid-export, and a new section covers keyset paging (_page=1, _sort_by=id, id[gt]=<last_id>), noting that it keeps the traversal stable but isn't a snapshot.
- Pagination termination: the loop continues only while next_page holds a usable URL, which covers both a missing key and null. The sample next-page URL now keeps the fields, sort, and page size, and is marked as shortened.
- HTTPS: the warning describes http links as an issue to be fixed, tells readers to rewrite them to https and use https links as they are, and no longer suggests --location-trusted or forwarding the Authorization header.
- Field selection and discovery: the troubleshooting entry now points to the product schema and the attribute definitions, and separates a misspelled field from a product that has no value for it. I haven't removed the entry about _fields on single-product GETs yet: our last live test found it ignored there, so we'll retest before changing it.
- Asset metadata: the page now says the export covers product data and asset metadata, that path isn't a download URL, and that the export alone isn't a restorable backup. It keeps the point that expansion saves a lookup per asset.
- Marketplace links: both links to the marketplace feed guide are gone, replaced by Filtering and query syntax and Sync your ERP.
- Suggested improvement: added a short Python export loop with incremental saving, checkpointing, bounded retries, and rate-limit pacing, plus the page-size tradeoff and a definition of "full catalog".

Open questions:
- Is id[gt] supported on every searchable resource, and do IDs always sort in creation order? We haven't tested _sort_by=id or id[gt] yet.
- What's the supported way to download an asset's file through the API? Can path be turned into a URL, and will the url field we've seen on asset responses be added to the spec?
- Could you share the October 13 OpenAPI? Our checks used the October 2 spec.
```

---

## Audit product data quality with filters

**Page:** `fumadocs/content/docs/guides/auditing-product-data-quality-with-filters.mdx` · **Page type:** How-to

### Run 2026-10-14

**Feedback from:** David, written review (seven numbered points plus a closing note on actionable, catalog-specific audits)
**Approved by the user:** all (X1, the V3 authentication prerequisite, not approved)

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1a | Separate missing, null, and empty values | Factual | Find incomplete products, steps 1-3 | Supported | Applied |
| F1b | `exists` doesn't show useful content | Factual | Step 2 | Supported | Applied |
| F1c | Don't claim `[length]=0` matches missing fields | Factual | Step 3 | Supported | Applied |
| F1d | Show the OR combination for absent, null, and empty | Factual | Step 3 | Supported | Applied |
| F1e | Whitespace: a positive length isn't meaningful content | Factual | Step 3 | Supported | Applied |
| F2a | Define scope by family, product level, status, destination | Scope | Intro, Prerequisites, procedure | Supported | Applied |
| F2b | GTIN is a business rule, not a required API field | Factual | Step 1 | Supported | Applied |
| F3a | `main_image_link` is account-specific; absence doesn't prove no images | Factual | Steps 1, 2, 7 | Supported | Applied |
| F3b | Separate thumbnail, media attribute, and media gallery checks | Factual | Steps 1, 2 | Supported (filters untested) | Applied |
| F4a | Completeness is configurable; names are examples | Factual | Step 6 | Supported | Applied |
| F4b | Use attribute definitions, not one product | Factual | Step 6 | Supported | Applied |
| F4c | Confirm the score format and scale | Factual | Step 6 | Supported in part (observed live) | Applied |
| F4d | Use a below-threshold example and explain the boundary | Factual | Step 6 | Supported | Applied |
| F5a | Select ids, SKUs, and audited fields; process every page | Scope | Missing | Supported | Applied |
| F5b | Keep the failed rules per product; avoid double-counting | Scope | Missing | Supported | Applied |
| F6a | Encode brackets in parameter names | Factual | Every example | Supported | Applied |
| F6b | Confirm the unknown-operator `400` claim; cite the reference | Factual | Step 4 | Confirmed live; reworded | Applied |
| F7a | Remove marketplace and Channel/product-list references | Scope | Step 7, Related articles | Supported | Applied |
| F7b | Remove duplicate related-article entries | Scope | Step 7 link and second card | Supported | Applied |
| F8 | Don't imply presence or a score guarantees marketplace readiness | Tone / factual | Description, intro, step 6 | Supported | Applied |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F8, F2a | New description ("Learn how to find products that break your own catalog rules…"); intro now says "Passing an audit means products meet the rules you defined, not that a marketplace or channel will accept them."; new prerequisite on catalog rules | David's feedback |
| F2a, F2b | New step 1 "Write down the rules you're auditing." with a rule/scope table (`product_family_id`, `status`, `product_level`) and "GTIN is optional in the API: only `sku` is required when you create a product." | Spec → `ProductCreateDto.required: ["sku"]`; `ProductOutputDto.product_level`, `product_family_id` |
| F1a, F1c, F1d | New step 2 with one bullet per check (`[!exists]=true`, `[null]`, `[length]=0`) and an OR-group example on `gtin`; removed "This matches empty values and missing ones together" | `config/api-testing.config.md` → quirk #100; status map → "`field[null]`" |
| F1b, F1e | New step 3 "Treat whitespace as empty in your own code." | David's feedback |
| F3a, F3b | New step 4 with bullets for `thumbnail_id`, a media attribute, and a media gallery attribute; `main_image_link` described as an account-specific text field; step 7 example now uses `thumbnail_id` | Spec → `ProductOutputDto.thumbnail_id`, `MediaAttributeGetOutputDto`, `MediaGalleryAttributeGetOutputDto`; quirk #53 |
| F4a-d | Step 6 rewritten: per-account configuration, list attribute definitions (`GET /api/v3/product-attributes`, `"type": "CompletenessAttribute"`), "numbers between 0 and 100, such as `85.71`", `website_ready%5Blt%5D=90` with the boundary, `[lte]`, and missing-score notes; removed the single-product read | Spec → `CompletenessAttributeGetOutputDto.attributes`; `bruno-collection/06-Product-Attributes/` (`85.71`); quirk #30 |
| F5a, F5b | New step 8 "Collect every page and record the failed rules per product." with a merged-by-`id` JSON example | Spec → `Pagination`; quirk #91 |
| F6a | Every bracketed name encoded (`status%5Bin%5D=Draft`); explanation that `--data-urlencode` encodes only the value | Quirk #11 ("URL-encode the brackets"); `next_page` links (`name%5Bicontains%5D=a`) |
| F6b | "[Filtering and Query Syntax] lists the supported operators. If you send one Plytix doesn't recognize, the request returns `400` and the error lists the operators it accepts." | Quirk #99: "Any invalid operator returns the same enumerated list" |
| F7a, F7b | Removed the marketplace guide link from step 7 and its card; second card is now Filtering and Query Syntax (`Filter` icon) | `endpoint-reviews/Plytix API v3 - endpoint visibility.xlsx` → channels Internal, pim-product-lists "To be removed" |

#### Not changed

- **X1 (not from David):** the prerequisite still presents the V3 bearer token as settled (FB-002). Offered, not approved.

#### Flags

Added: FB-031, FB-032 · Resolved: none · Updated: FB-015 (F1) (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- `reference/v3/filtering-query-syntax.mdx` (line 39 and curl examples): bracketed names aren't encoded by `--data-urlencode`.
- `guides/exporting-your-full-catalog.mdx` (`id[gt]`) and `guides/syncing-your-erp-with-plytix.mdx` (`modified[gte]`, `modified[lt]`): same encoding fix.
- `guides/building-marketplace-specific-product-feeds.mdx`: rework or remove.
- Run `endpoint-tester` on the filters in FB-031 and on completeness values (FB-032).

#### Reply to David

```text
Thanks, David. I've updated Audit product data quality with filters:

1. Missing, null, and empty values: each now has its own check ([!exists], [null], [length]=0), with an OR example that catches all three. The page no longer says [length]=0 matches missing fields, and it explains that exists or a positive length doesn't mean useful content, so readers trim text values in their own code.
2. Scope and business rules: a new first step asks readers to write down their rules and scope them by family, product level, or status. GTIN is now presented as a business rule, since the API only requires sku.
3. Images: main_image_link is no longer used as the image check. The page separates checking the thumbnail, a required media attribute, and a media gallery, and says a missing value in one field doesn't prove a product has no images.
4. Completeness: described as configured per account, with website_ready as an example. Readers list the attribute definitions instead of reading one product. The example now uses [lt]=90 to find products below the threshold, explains what happens at exactly 90, and says a high score doesn't mean marketplace readiness.
5. Full audit result: a new step covers selecting id, sku, and the audited fields, following next_page while it holds a usable URL, and merging checks by id with the failed rules per product.
6. Request examples: bracketed parameter names are now encoded, for example status%5Bin%5D=Draft. The operator sentence points to the reference first. Our live tests confirm that an unrecognized operator returns 400 with the list of accepted operators, so that part stays.
7. Related links: the marketplace feed references and the Channel and product list description are gone, including the duplicate. The second card now links to Filtering and query syntax.

Open questions:
- Do product searches accept product_family_id=, product_level=, and thumbnail_id[!exists]? Does [length]=0 match an empty media gallery?
- Is [null] sent with no value, and can functions chain (for example [trim][length]=0) to catch text that's only whitespace?
- Does [!exists] also match an empty string or an empty list?
- Is a completeness score always a percentage from 0 to 100, and does a product outside a completeness attribute's scope have no score or 0?
- Is a product's attributes map keyed by the attribute's name or its label?
```

---

## Build a marketplace-specific product feed

**Page:** `fumadocs/content/docs/guides/building-marketplace-specific-product-feeds.mdx` · **Page type:** How-to

### Run 2026-10-14

**Feedback from:** David, written review (the guide's core workflow depends on private Channels endpoints; three approaches proposed)
**Approved by the user:** option A, rewrite around an external feed (F1-F5)

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1 | Channels endpoints are private; creating, scheduling, and reading a channel is out of public scope | Factual / Scope | Intro; Create the feed and connect it, steps 2-4 | Supported | Applied |
| F2 | The dashboard note doesn't fix this, because channels are also created and configured in the interface | Factual | Build and publish the feed from the dashboard | Supported | Applied |
| F3 | Presence in the internal OpenAPI doesn't mean public availability | Factual | Whole page | Supported (our IA note and glossary are stale) | Applied |
| F4 | Choose: external feed, native channels via the interface, or exclude the guide | Structure | Whole page | User chose option A | Applied |
| F5 | Update related links and descriptions that advertise channel management through the API | Scope | Description, intro, Related articles | Supported | Applied on this page; other pages listed as follow-ups |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1, F2, F4 | Page rewritten around an external feed. Removed the product list, channel create, schedule, and read-back steps, the `409`/`502` notes, and the dashboard section. New procedure "Generate the feed from product data": map fields, request the scoped products from `GET /api/v3/products`, read every page (links to the Export guide's script), transform with `build_feed.py` (skips and records products missing required fields), deliver and refresh on your schedule | `endpoint-reviews/Plytix API v3 - endpoint visibility.xlsx` (channels Internal, pim-product-lists To be removed, products Public); `before-writing.md` line 37 (use case 6, "Channel-specific export") and line 135 ("Channels are not in the API") |
| F3, F5 | New description ("Learn how to read a filtered product set from the V3 API and turn it into a marketplace feed file that your own integration builds and delivers."); intro states "this guide doesn't create or configure a Plytix channel" and links the Help Center's Creating a channel and Managing channels articles; Related articles now Export your full catalog and Audit product data quality with filters | `materials/help-center/creating-a-channel.md`, `managing-channels.md` (source URLs) |
| F4 | Step 4 states that `assets` returns metadata and a storage `path`, not a download URL, so image links need a separate plan | Spec → `AssetOutputDto.path`; FB-030 |
| (rewrite) | Prerequisite now uses the version-dependent authentication wording from Sync your ERP | FB-002; `guides/syncing-your-erp-with-plytix.mdx` |

#### Not changed

- Nothing on this page. Other pages that link here or describe channel management through the API are listed below.

#### Flags

Added: none · Resolved: none · Updated: FB-030 (F4) (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- `guides/getting-notified-webhooks-and-automations.mdx`: channel API webhook callout (line 24) and the card linking here (line 44).
- `guides/platform-mcp/practical-examples.mdx` (line 107): links here.
- `reference/v3/channels/` and `reference/v3/pimproductlists/`: still in navigation.
- `information-architecture.md` (line 129) and `glossary.md` (Channel entry): stale "channels have an API" notes; confirm with the project lead.

#### Reply to David

```text
Thanks, David. I've reworked Build a marketplace-specific product feed around your first option, an external feed:

- The channel and product list steps are gone, along with the dashboard note. The guide no longer uses any Channels or PIM product list endpoints.
- It now reads the products in scope from the public product search, selects the mapped fields, pages through every result, and transforms them into a feed file the integration builds and delivers on its own schedule. A short Python example writes the CSV and records products missing required fields.
- The intro says plainly that this doesn't create or configure a Plytix channel, and points readers who want Plytix to build the feed to the Help Center's channel articles.
- The description and related links no longer mention managing channels through the API. A few other pages still do (the webhooks guide and some reference pages), and I'll update them in a separate pass.

Open question:
- Marketplace feeds usually need image links. What's the supported way to get a file URL for an asset through the API? Expanded assets only carry a storage path.
```

---

## Safely remove categories, assets, or relationships

**Page:** `fumadocs/content/docs/guides/safely-removing-categories-assets-or-relationships.mdx` · **Page type:** How-to

### Run 2026-10-14

**Feedback from:** David, written review (six points; notes the category-unlink and thumbnail-update examples match the current specification)
**Approved by the user:** all (X1, the V3 authentication prerequisite, not approved)

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1 | Relationship DELETE removes the whole relationship-type link; say so from the intro | Factual | Intro; Remove a relationship, step 2 | Supported | Applied |
| F2 | Recheck "`thumbnail_id` is the only asset write"; the schema says media attributes | Factual | Manage assets from the dashboard | Supported (value format unconfirmed, FB-006) | Applied |
| F3a | `thumbnail_id: null` is supported | Factual | Thumbnail, step 2 | Already aligned | Not changed |
| F3b | Verify when clearing the thumbnail drops the asset from `assets` | Factual | Thumbnail, step 2 | Supported (over-claimed) | Applied |
| F3c | Distinguish clearing a thumbnail from deleting the DAM asset | Factual | Thumbnail section | Supported | Applied |
| F4a | Treat `409` as success only when it confirms the same link | Factual | Troubleshooting, 409 | Supported | Applied |
| F4b | Distinguish an already absent link from a missing product on repeated unlink | Scope | Troubleshooting (new) | Supported in part | Applied |
| F5 | Read-back is verification, not a requirement; don't promise every field unchanged | Factual / Tone | Description, intro, steps, Troubleshooting | Supported | Applied |
| F6a | Remove the marketplace guide link | Scope | Not on this page | Not locatable | Not changed |
| F6b | Verify error messages and link-response bodies | Factual | Step 3, Troubleshooting | Confirmed live; `201` body added | Applied |
| F6c | Scope the hidden `_ids` explanation to internal relationship fields | Factual | Step 1; Troubleshooting | Supported | Applied |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1, F5 | New description ("Remove a category or a relationship link from a product, or change its thumbnail, through the V3 API while keeping the product's other links."); intro now says removing a relationship link "removes every related product the product has under that relationship type, so it isn't a way to remove a single related product" and that a `204` "confirms the change"; relationship step 2 adds "including every related product listed under it for this product. You can't use it to remove one related product." | `bruno-collection/17-Product-Relationships/Manage Product Relationship Link.bru` → "this only removes the entire relationship-type link (all related products under that `relationship_id` for this product)" |
| F2 | Section renamed "Connect other assets to a product": no link endpoint (`405`); assets managed through media and media gallery attributes per the schema; value format unconfirmed | `config/api-testing.config.md` → quirks #96, #107; spec → `ProductUpdateInputDto`: "Assets are managed through media attributes." |
| F3b, F3c | Thumbnail step 2: clearing changes only the reference; the asset stays in Plytix DAM and `DELETE /api/v3/assets/<asset_id>` is the separate deletion; the `assets` side effect reported as observed only, with the media-reference case unconfirmed | Quirk #97; spec → `DELETE /api/v3/assets/{identifier}` |
| F4a | 409 accordion: treat as success only if the IDs in the `AlreadyExists` description match, or a read shows the link | `bruno-collection/02-Products-v3/Link Category to Product.bru` → `"'<category_id>' is already linked to products <product_id> through 'categories'"` |
| F4b | New accordion "`DELETE /products/<id>/categories/<category_id>` returns 404": "not linked" means already done; any other `404`, check the product | Quirk #105 |
| F5 | Category step 2 drops "every other field on it is untouched"; category step 4 and relationship step 3 renamed "Check the result, if your integration needs it."; 204 accordion: "That status confirms the write succeeded." | David's feedback |
| F6b | Category step 3 now shows the `201` body `{"data": {"id": "<category_id>"}, "errors": []}` | Quirk #94 |
| F6c | Step 1 and the `_fields=category_ids` accordion now say "the ID arrays behind a product's links, such as `category_ids` and `asset_ids`" | Quirk #55 ("`_ids` fields are hidden to prevent exposure of denormalization") |

#### Not changed

- **F3a:** the page already documents `{"thumbnail_id": null}`.
- **F6a:** this page has no marketplace guide link; its cards are Sync your ERP and Reconstruct parent/variant hierarchies.
- **X1 (not from David):** the prerequisite still presents the V3 bearer token as settled (FB-002). Offered, not approved.

#### Flags

Added: FB-033, FB-034 · Resolved: none · Updated: FB-006 (F2), FB-024 (F1) (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- Run `endpoint-tester` on clearing `thumbnail_id` for a product whose asset is also in a media attribute (FB-033), and on unlinking a category from a nonexistent product (FB-034).

#### Reply to David

```text
Thanks, David. I've updated Safely remove categories, assets, or relationships:

1. Relationship removal scope: the introduction and the relationship step now say the DELETE removes the product's whole link to that relationship type, including every related product under it, so it isn't a way to remove one related product. The relationship type and the products stay.
2. Asset limitation: the assets section no longer says thumbnail_id is the only asset write. It follows the product schema (assets are managed through media and media gallery attributes) and notes that the value format for those writes isn't confirmed yet.
3. Thumbnail side effects: the page now separates clearing a thumbnail from deleting the asset in Plytix DAM, and only reports what we observed about the assets list (it emptied when the thumbnail was the product's only asset).
4. Idempotent errors: a 409 counts as success only when the IDs in the "already linked" message match, or a read shows the link. A new entry covers repeated unlinks: a "not linked" 404 means the link is already gone, and any other 404 means checking the product first.
5. Read-back: the 204 is now described as confirming the change, the follow-up GET is optional verification, and the page no longer promises that every other field stays unchanged.
6. Runtime claims: the link response now shows the exact 201 body, the error messages match our live captures, and the hidden _ids explanation is limited to the ID arrays behind a product's links, such as category_ids and asset_ids. This page had no marketplace guide link, so nothing changed there.

Open questions:
- Does clearing thumbnail_id remove the asset from the product's assets list even when a media or media gallery attribute still references it?
- What does DELETE /products/{id}/categories/{category_id} return when the product doesn't exist, and is the "is not linked to" description stable enough for clients to match on?
- What value does a media or media gallery attribute accept in a product PATCH?
```

---

## Reconstruct parent/variant hierarchies

**Page:** `fumadocs/content/docs/guides/reconstructing-parent-variant-hierarchies.mdx` · **Page type:** How-to

### Run 2026-10-14

**Feedback from:** David, written review (reconstruction workflow, family-model endpoint, children and sub-variants, family and inheritance rules, `overwritten_attributes`, prerequisites and response handling, unlinking)
**Approved by the user:** all

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1 | Lead with reading existing products and assembling the structure | Structure / flow | Build and read the hierarchy, lines 17-81 | Supported | Applied |
| F2 | Keep creation as an optional example, or rename the guide | Structure / flow | Same | Supported | Applied |
| F3 | Replace `/product-family-models/{family_id}` | Factual | Step 5, lines 72-79 | Supported | Applied |
| F4 | Use family attribute endpoints; explain `level` and `attribute_id` | Factual | Step 5, line 79 | Supported | Applied |
| F5 | `product_level`/`num_variations` don't list children; add a `parent_id` query | Factual / scope | Step 4, line 70 | Supported (spec; untested live) | Applied, flagged FB-035 |
| F6 | Handle pagination | Scope | Not on the page | Supported | Applied |
| F7 | Explain how to get sub-variants | Scope | Not on the page | Supported (spec; untested live) | Applied, flagged FB-035 |
| F8 | Select `id`, `sku`, `parent_id`, `product_family_id`, `product_level` | Scope | Not on the page | Supported | Applied |
| F9 | Verify that a variant gets its family from the parent | Factual | Step 3, line 61 | Supported (verified live) | Applied |
| F10 | Verify the matching-family rule and the exact error | Factual | Step 3, line 61 | Supported (verified live) | Applied |
| F11 | Verify the account restriction and the exact error | Factual | Step 5, line 81 | Supported (verified live) | Applied |
| F12 | Show the link `level`; document the default if omittable | Factual | Step 1, line 39 | Level: Supported. Default: Unverifiable | Applied, flagged FB-036 |
| F13 | Qualify `overwritten_attributes` | Factual | Read which values a variant overrides, line 89 | Supported | Applied, flagged FB-037 |
| F14 | An existing family shouldn't be a prerequisite | Structure | Prerequisites, line 15 | Supported | Applied |
| F15 | Match the create response to the schema; don't promise omitted fields | Factual | Step 2, line 50 | Supported | Applied |
| F16 | Add a compact rebuilt-output example | Scope | Not on the page | Supported | Applied |
| F17 | If unlinking is added, use `PATCH {"parent_id": null}` | Factual (conditional) | Not on the page | Not applicable | Not changed |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1 | New first procedure "Rebuild the hierarchy from existing products": read all products, group by `parent_id`, read one branch, read family levels, assemble output. Intro and description rewritten around reconstruction. | Page title; `information-architecture.md:45` |
| F2 | Creation moved to a final "Create a hierarchy to test against" section; title kept | Same |
| F3 | `GET /product-family-models/<family_id>` step removed | `config/api-testing.config.md` → quirk #111: "all -> `404 NotFoundError`"; absent from the 2026-10-02 spec |
| F4 | Rebuild step 4 reads `GET /product-families/<family_id>/attributes` and explains `attribute_id` and `level` (`parent_level`, `variant_level`, `no_level`, or `null`); mentions `_fields=family_attributes.*` | Spec → `FamilyAttributeOutputDto.level`, `ProductFamilyOutputDto.family_attributes` |
| F5 | Rebuild step 2: "Don't rebuild the tree from `product_level` or `num_variations`… `parent_id` is the only field that connects a child to its parent." Step 3 shows `parent_id=<parent_id>` and `parent.sku=<sku>` | Spec → `GET /api/v3/products` filter grammar; `_API V3 - 08_10_2026.pdf` → `parent.sku=ABC` |
| F6 | Follow `pagination.next_page` until missing, `null`, or empty; rewrite `http://` to `https://`; link to Export your full catalog | Spec → `Pagination`; quirk #92 / FB-012 |
| F7 | Grouping produces level 3 because a sub-variant's `parent_id` points at its variant; per-branch query repeats with the variant's ID | Spec → `ProductLevel`: "SUB_VARIANT (3): Sub-variant of a variant"; V1 Postman variants section |
| F8 | `_fields` for the five fields in steps 1 and 3 | Spec → `ProductOutputDto` |
| F9 | "Leave `product_family_id` out: the variant takes its family from the parent." | Quirk #98 (2026-10-08) |
| F10 | "A different family returns `422` with an error that names no field: `{"name": "ValidationError", "description": "product data validation failed"}`." | Quirk #98 |
| F11 | `403` limited to the level-change `PATCH` and `parent_attributes`/`variant_attributes` on family create, with the full `Forbidden` body | Status-gating rule #4 (2026-10-14); quirks #61, #73 |
| F12 | Link example sends `"level": "no_level"`; "Send it on every link, because the level an attribute gets when you leave it out isn't documented." | `_API V3 - 08_10_2026.pdf`; `Create Family Attribute Link.bru` |
| F13 | Overrides section: the array lists overrides only; a missing attribute may be inherited, `no_level`, calculated, or unset; empty on accounts without inheritance; combine with `level` and parent/variant values | Spec → `overwritten_attributes`: "Overwritten attribute names"; FB-021 retest |
| F14 | Prerequisite is now "Products already linked as parents and variants", linking to the creation section | — |
| F15 | "returns `201` with the new product in `data`, without expanded relations"; removed "leaving out any field you didn't set" | Spec → `CreateProductsResponse.data` → `ProductCreateOutputDto`: "without relationship expansions" |
| F16 | Rebuild step 5 adds a nested JSON example, labeled as integration output, not an API response | — |

#### Not changed

- **F17:** the guide doesn't add unlinking. The spec supports `PATCH {"parent_id": null}` (`ProductUpdateInputDto.parent_id`), untested live (FB-022).

#### Checklist

- Possible Fail on "Fields with their own allowed values are listed as bullets": `product_level` and `level` values stay inline in prose, as on the previous version. Reported, not changed.

#### Flags

Added: FB-035, FB-036, FB-037 · Resolved: none · Updated: FB-005 (F3), FB-008 (October 13 spec) (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- `.claude/skills/writer/references/style-guide.md` ("Procedure section headings" table): replace "Build and read the hierarchy" with "Rebuild the hierarchy from existing products".
- `fumadocs/content/docs/guides/migrating-to-v3/endpoint-mapping.mdx`: its FLAG comment says this guide reads the hierarchy from `num_variations`.
- `.claude/skills/writer/references/glossary.md`, Variant entry: still says "up to four levels".
- Run `endpoint-tester` on `parent_id=` and `parent.sku=` filters, a sub-variant create, and a family-attribute link without `level` (FB-035, FB-036).

#### Reply to David

```text
Thanks, David. I've updated Reconstruct parent/variant hierarchies:

- Workflow: the guide now leads with reconstruction. It reads every product with id, sku, parent_id, product_family_id, and product_level, groups them by parent_id, and assembles the tree. Creating a family, parent, and variant is now an optional last section for testing, and the title stays.
- Family-model endpoint: removed. The guide reads levels from GET /product-families/{id}/attributes (or family_attributes.* on the family search) and explains each row's attribute_id and level.
- Children and sub-variants: a new step lists one parent's children with parent_id=<id> (or parent.sku), paged through next_page. Sub-variants come from the same query with a variant's ID, or from the same grouping. The page also says product_level and num_variations don't list children.
- Family and inheritance rules: we verified the family assignment and the matching-family rule live, and the page now shows the exact 422 error. The 403 is limited to the two requests we've seen it on, with the exact body. The link example now sends "level": "no_level", and the page says to always send level, since the default isn't documented.
- overwritten_attributes: qualified as you suggested, including that the array stays empty on accounts without inheritance, even when a variant holds its own value.
- Prerequisites and responses: an existing family is no longer required, the create response is described as the new product without expanded relations (no promise about omitted fields), and there's a compact example of the rebuilt output.
- Unlinking: not added, since the guide doesn't cover it. If we add it later, it'll use PATCH with {"parent_id": null}, separate from DELETE.

Open questions:
- Is filtering products by parent_id and parent.sku supported, and is a sub-variant created by setting parent_id to a variant's ID?
- Does a parent's num_variations count its sub-variants, or only its direct variants?
- Which level does a family-attribute link get when level is left out?
- When exactly does Plytix add an attribute to overwritten_attributes?
```

---

## Bulk operations for large catalogs (internal draft)

**Page:** `internal-drafts/guides/bulk-operations-for-large-catalogs.mdx` (moved from `fumadocs/content/docs/guides/bulk-operations-for-large-catalogs.mdx`) · **Page type:** How-to

### Run 2026-10-14

**Feedback from:** David, written review (keep the guide unpublished as an internal draft; remove public Bulk API references; split topics if published later; code example, `409` handling, unsupported statements)
**Approved by the user:** all (F1 as Option A, F5, F6, F7; inbound pages not included)

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1 | Keep the guide unpublished as an internal draft: no public URL, nav, search, links, MCP, or llms exports | Scope | Whole page; `guides/meta.json` line 18 | Supported | Applied (Option A) |
| F2 | "We could see if we want it in a url but not indexed or linked" | Question / future option | n/a | Not applicable now | Not changed |
| F3 | Remove public Bulk API references elsewhere | Scope | Other pages (endpoint mapping and Documentation MCP guide not locatable) | Not applicable to this page | Not changed; follow-up, FB-038 |
| F4 | Split into a V3-only guide if publication is revisited | Structure | Whole page | Future | Not changed |
| F5 | Code has no pacing or retries and discards the error response | Factual | Step 4, lines 58-63 | Supported | Applied |
| F6 | Don't treat every `409` as success | Factual | Step 5, line 67 | Supported | Applied |
| F7 | Remove unsupported statements about silent failures and customer feedback | Factual | "Before reaching for the older Bulk API", lines 69-78 | Contradicted as "unsupported" (`before-writing.md`), section removed under F1/F3 | Applied |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1 | File moved to `internal-drafts/guides/` at the repo root (outside `fumadocs/content/`, so no route, search, MCP, or llms export) with `git mv`; `"bulk-operations-for-large-catalogs"` removed from `fumadocs/content/docs/guides/meta.json` | `materials/transcripts/kick_off_2.md` → "which is not public because we are not offering to everyone"; `fumadocs/lib/source.ts` loads all of `content/docs` into the source used by search, MCP, and llms routes |
| F5 | Step 4 loop paces with `pause=0.5`, retries `429`, `5xx`, and `000` up to three times with a growing delay, and logs ID, status, and response body to `results.log`; explanation paragraph added | Page steps 3-4; FB-028 |
| F6 | "A retried `POST` for a SKU that already exists returns `409`, but don't count that as success on its own… Search for the SKU, confirm it's the product you meant to create, and `PATCH` it if its values differ." | `config/api-testing.config.md` → quirk #33; Sync ERP guide line 154 |
| F7 | Removed the "Before reaching for the older Bulk API" section (and its FLAG comment), the Bulk API clause in the intro, and the Bulk API mention in the description (now "Process large product catalogs reliably with paced single-item V3 requests, per-item result tracking, and retries limited to the items that failed.", 147 characters) | Feedback F1/F3; `Bulks Documentation (API) (Limited to Large Clients).pdf` |

#### Not changed

- **F2:** a later decision; would need code changes (filter from search, MCP, and llms, plus `noindex`).
- **F3:** other pages; listed as follow-ups. The user approved this page only.
- **F4:** only if publication is revisited. The draft now covers V3 only.

#### Flags

Added: FB-038 (open), FB-039 (resolved) · Resolved: FB-039 · Updated: FB-028 (F5) (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- 11 inbound references on 9 pages now 404 and some mention the Bulk API: `guides/migrating-to-v3/index.mdx`, `guides/migrating-to-v3/not-migrated-and-new-in-v3.mdx`, `guides/syncing-your-erp-with-plytix.mdx`, `reference/v3/pagination.mdx`, `reference/v3/updates-and-deletes.mdx`, and four `guides/platform-mcp/` pages.
- `.claude/skills/writer/references/information-architecture.md` line 46 and the style guide's procedure-heading table still list the guide.
- Redeploy if the site is live, and check whether the old URL was indexed.

#### Reply to David

```text
Thanks, David. I've taken Bulk operations for large catalogs off the portal:

- Keep the draft private: I moved the guide out of the docs site into an internal drafts folder in our repo and removed it from the navigation. After the next deploy it has no URL and isn't in search, related articles, the Documentation MCP, or the Markdown/llms exports.
- Remove public references elsewhere: not done yet. Other pages still link to the guide, and the migration guide still mentions the Bulk API. I'll clean those up in a separate pass.
- Separate the two topics: noted for when we revisit publication. The Bulk API section is already out of the draft, so what remains covers only V3.
- Code example: the loop now paces requests, retries 429, 5xx, and failed connections, and logs each item's status and response body.
- 409 handling: the draft no longer treats a 409 as success. It says to search for the SKU, confirm it's the intended product, and update it if its values differ.
- Unsupported statements: removed along with the Bulk API section.

Open questions:
- For the MCP guide, did you mean the Platform MCP guide? The Documentation MCP guide doesn't mention the Bulk API, but the Platform MCP practical examples link to this guide for large batches.
- We couldn't find a Bulk API reference on the Endpoint mapping page. Is there one we missed?
```

---

## Connect an AI assistant to the Plytix docs

**Page:** `fumadocs/content/docs/guides/documentation-mcp.mdx` · **Page type:** How-to

### Run 2026-10-14

**Feedback from:** David, written editorial review (WriteChoice implements the server, so Plytix can't validate its behavior independently)
**Approved by the user:** all (F1, F4, F5, F8; X1 not included)

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1 | Say it searches and reads public docs, no account access; replace "can't write anything anywhere" | Tone / factual | Intro, line 8; Prerequisites, line 23; accordion "read-only", line 148 | Supported | Applied |
| F2 | Confirm endpoint, client configs, authentication, tool names, responses against the deployment | Factual | Whole page; FLAG, lines 12-14 | Unverifiable until deployed | Not changed; FB-040 |
| F3 | Add a successful connection and a cited query example | Scope | Verify the connection | Unverifiable until deployed | Not changed; FB-040 |
| F4 | Replace the API-key-to-bearer-token test question | Tone / factual | Verify the connection, step 2, line 93 | Supported | Applied |
| F5 | Make troubleshooting less absolute | Factual | Step 3, line 104; accordion "server-failed", line 139 | Supported | Applied |
| F6 | Keep the Bulk draft and private Channels docs out of MCP, search, and llms exports | Scope | Not on this page | Not applicable | Not changed; added to FB-038 |
| F7 | Keep Documentation MCP and Platform MCP distinct; Platform MCP link only if approved | Scope | No Platform MCP reference on the page | Already aligned | Not changed; FB-041 |
| F8 | Retrieval is something the assistant can use, not a guarantee; encourage citations | Tone / wording | Description, line 3; intro; lines 108, 116; accordion "no-citation", line 145 | Preference (passes) | Applied |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1 | Intro: "lets an AI assistant search and read the public pages of these docs". Prerequisites: "The Documentation MCP searches and reads the public documentation only. Its tools can't access or change your Plytix account data. That applies to this server's tools: other servers or tools connected to your assistant keep their own capabilities." Accordion: "The Documentation MCP's tools search and read the published pages only. They have no access to your Plytix account, so they can't read or change your products." | `fumadocs/app/api/mcp/route.ts` (`registerSourceTools`, `registerDocsSearchTool`; no auth, no PIM calls) |
| F4 | Step 2 example: "Using the Plytix Documentation MCP, explain V3 product filtering and cite the relevant page.", with a link to Filtering and query syntax and a note that an uncited answer may come from the model's own knowledge | FB-002; `reference/v3/filtering-query-syntax.mdx` |
| F5 | Step 3: a tool list "means the server is up and answering", then check client configuration; the browser description lists supported protocol versions. Accordion: check the endpoint itself, since the site and endpoint "can be up or down independently" | `route.ts` (`GET` returns `protocolVersions`, `listTools()` uses the same request as the curl); `INFRA-DEPLOYMENT-OPTIONS.md` Option 1 |
| F8 | Description: "…so it can search and cite the current docs." (143 characters). Intro: "Whether it uses the server for a given answer depends on your client and your prompt, so ask it to cite the page it used." Line 108: "Your assistant decides when to call them… asking for the source page makes it more likely to use them, and lets you check the answer." Line 116: "Together, they help with questions that are slow to answer by hand, such as:". Accordion prompt: "Using the Plytix Documentation MCP, …" | Feedback F8; style guide |

#### Not changed

- **F2, F3:** need the final domain and a deployed endpoint; example output would be invented until then (FB-040).
- **F6:** not on this page. The Bulk draft already left `content/docs/`; the Channels reference pages are an existing follow-up.
- **F7:** the page has no Platform MCP reference; the Platform MCP pages in the sidebar are raised as FB-041.
- **X1 (not from David):** the Authentication card's "exchange API credentials for a bearer token" wording (FB-002). Offered, not approved.

#### Flags

Added: FB-040, FB-041 · Resolved: none · Updated: FB-038 (F6, partly answered) (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- `reference/v3/channels/` and `reference/v3/meta.json`: remove from the public site (F6).
- `guides/meta.json` and `guides/platform-mcp/`: remove from the portal if FB-041 isn't approved.
- `glossary.md`: add a "Documentation MCP" entry.
- After deployment: test the client configurations and curl check, then add captured output to "Verify the connection" (FB-040).

#### Reply to David

```text
Thanks, David. I've updated Connect an AI assistant to the Plytix docs:

- Scope: the page now says the server searches and reads the public documentation only and can't access or change Plytix account data. "Can't write anything anywhere" is gone, and the page notes that other tools connected to an assistant keep their own capabilities.
- Setup against the deployment: not done yet. We'll test every client configuration, the authentication requirements, the tool names, and the responses once the final endpoint is live, and add a real example of a connection and a cited answer then.
- Verification question: replaced with "Using the Plytix Documentation MCP, explain V3 product filtering and cite the relevant page."
- Troubleshooting: a working tool list now means the server is up, not that everything else is client configuration, and readers check the MCP endpoint itself rather than the docs site. We'll recheck the curl request against the protocol version on the final deployment.
- Approved public content only: the Bulk draft is out of the site, so it leaves the MCP tools, search, and the Markdown and llms exports at the next deploy. This page never linked to it. The Channels reference pages are still published, and I'll remove them in a separate pass.
- Platform MCP: this page doesn't mention or link the Platform MCP.
- Retrieval: the page now says the assistant can use the docs, depending on the client and the prompt, and encourages asking for the source page.

Open questions:
- What will the production docs domain be, and which hosting option has your infrastructure team chosen?
- Has the Platform MCP roadmap message been approved? Its pages are still in the guides navigation. If not, we'll take them out of the portal.
```

---

## Not migrated and new in V3

**Page:** `fumadocs/content/docs/guides/migrating-to-v3/not-migrated-and-new-in-v3.mdx` · **Page type:** Reference

### Run 2026-10-14

**Feedback from:** David, written review against the October 13 OpenAPI ("Required changes" 1-7, plus dating and status groups)
**Approved by the user:** all (F1 as Option A)

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1 | Bulk API is V1, not V2; separate the V3 contract, legacy, and future V3 | Factual | Bulk operations, line 25 | Supported, but conflicts with David's Bulk-draft instruction | Applied (Option A, no legacy mention); FB-042 |
| F2 | Product-to-asset: media attributes are the V3 route; keep asset content separate | Factual | Table, line 17 | Supported | Applied; added to FB-006 |
| F3 | Account search: legacy status explicit for all six rows; dashboard isn't a replacement; no retirement | Factual | Line 12; rows 20-21 | Supported | Applied; FB-043 |
| F4 | Filter discovery: say what `product-attributes` gives; link filtering reference | Factual | Row, line 18 | Supported | Applied |
| F5 | New entry points vs. views; read-only search vs. nested management; public scope | Factual / structure | Lines 27-36 | Supported | Applied |
| F6 | V2 products-only beta; relationship `DELETE` is a new route, not capability | Factual | Line 40 | Supported | Applied; added to FB-023 |
| F7 | "Two versions" made conditional | Tone / factual | Intro, line 8 | Supported | Applied |
| F8 | Date the inventory; distinguish status groups | Structure | Intro, tables | Supported | Applied |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1 | Bulk section: "The current V3 contract has no bulk create, update, or delete endpoints. Bulk endpoints are part of Plytix's V3 design (planned), but there's no V3 bulk call to migrate to yet." Points to rate limits; legacy Bulk API mention and the hidden-draft link removed | Bulk PDF (`/api/v1/bulk/products`); status map "Bulk operations (pp. 13–15)"; no `bulk` path in the 2026-10-02 spec; Bulk-draft feedback F3 |
| F2 | Asset link row: "Alternative in V3, unconfirmed", media and media gallery attributes plus `thumbnail_id`, keep on V1 for now. Asset content row: an update changes `filename` and `alt_text`, not the file | Spec → `ProductUpdateInputDto`: "Assets are managed through media attributes"; `AssetUpdateInputDto` (`filename`, `alt_text`); `openapi_pimv1.json` → "Link an existing asset to a product media attribute" |
| F3 | Lead-in: "All six endpoints below remain documented in the V1/V2 reference…"; account rows "Legacy only" with "doesn't replace searching them through the API" | `openapi_pimv1.json` → tag `accounts` |
| F4 | Filter row: `product-attributes` returns definitions with `type`, not system fields, asset or relationship fields, or operators; links Filtering and query syntax | Spec → `ProductAttributeGetBaseOutputDto` |
| F5 | Section renamed "New entry points in V3"; table columns "What it is" and "Managed through"; three entries described as views of existing associations, read-only, managed through nested paths | Spec (GET-only collections, nested write paths); `openapi_pimv1.json` (V1 family attribute and relationship paths); `endpoint-reviews/Plytix API v3 - endpoint visibility.xlsx` (all Public); quirk #74 |
| F6 | V2 `DELETE` described as "the same job V1 does with `/api/v1/products/{product_id}/relationships/{relationship_id}/unlink`, so it's a different route rather than a new capability" | `openapi_pimv1.json` → both titled "Remove products from a relationship"; tag "products V2 BETA" |
| F7 | "Keep a legacy call wherever your integration needs a capability with no confirmed public V3 equivalent, and move everything else to V3." | Feedback F7 |
| F8 | Intro: "It reflects the V3 OpenAPI dated 2026-10-02 and will change as V3 expands." Status groups list (Legacy only, Alternative in V3, Planned) and a Status column | `openapi_pimv3_20261002 (Latest spec).json`; FB-008 |

#### Not changed

- Title and description kept; still accurate.

#### Flags

Added: FB-042, FB-043 · Resolved: none · Updated: FB-006 (F2), FB-023 (F6), FB-008 (October 13 spec) (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- `guides/migrating-to-v3/index.mdx`: make "usually ends up calling both versions" (line 8) and the "Running both versions is the normal end state" callout (line 51) conditional; remove the V2 Bulk API sentence and hidden-draft link (line 48).
- `guides/migrating-to-v3/endpoint-mapping.mdx`: align its rows with the same status groups.

#### Reply to David

```text
Thanks, David. I've updated Not migrated and new in V3. The page is now dated against the V3 OpenAPI of 2026-10-02 and sorts every entry into legacy only, alternative in V3, or planned:

1. Bulk operations: the section now says only that the current V3 contract has no bulk endpoints and that bulk is planned in the V3 design. Following your note on the Bulk draft, it no longer mentions the legacy Bulk API or links to that guide.
2. Product-to-asset assignment: listed as an unconfirmed V3 alternative through media and media gallery attributes, kept separate from replacing an asset's file, which stays on V1.
3. Account search: all six rows are marked as documented in V1, and the dashboard is described as no replacement for searching through the API. Nothing implies retirement.
4. Filter discovery: the row explains what GET /api/v3/product-attributes returns and links to the V3 filtering reference for system fields, operators, and the rest.
5. New entry points: asset lists are a new resource, and the other three are described as read-only views of existing associations, managed through the nested family and product endpoints. All four are marked Public in the endpoint visibility review.
6. V2: the products-only beta description matches the legacy reference, and the relationship DELETE is now described as a different route for what V1 does with /unlink.
7. Migration outcome: the page now says to keep a legacy call only where the integration needs a capability with no confirmed public V3 equivalent.

Open questions:
- Should migration pages mention the legacy V1 Bulk API at all, for example as "available to some accounts, ask your Plytix contact", or stay silent? Can we say publicly that bulk is planned for V3?
- Are credential and membership search planned for V3, staying V1-only, or due for retirement?
- What value does a media or media gallery attribute accept in a product PATCH?
- Could you share the October 13 OpenAPI? This page is checked against the October 2 version, the newest we hold.
```

---

## Migrating to V3

**Page:** `fumadocs/content/docs/guides/migrating-to-v3/index.mdx` · **Page type:** How-to

### Run 2026-12-04

**Feedback from:** David, December update (three messages, numbered D1-D19 in `materials/project-references/brief/2026-12-04-david-december-update.md`), with the Dev appendix of 2026-12-03. Page 3 of the December page-by-page pass.
**Approved by the user:** all (F1-F7)

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1 | D2: PATCH returns `200` with the updated resource in `data` | Factual | Step 7, lines 159, 164, 168; troubleshooting, line 193 | Supported | Applied |
| F2 | D3 and the December 3 baseline: link routes changed | Factual | Step 5 table, lines 134-141 | Supported | Applied |
| F3 | D1 baseline: attributes moved to `/api/v3/product-attribute-definitions` | Factual | Step 4, line 117 | Supported (FB-065) | Applied |
| F4 | D1 baseline: asset create takes `downloaded_from` instead of `url` | Factual | Keep on V1/V2 table, line 40; troubleshooting, line 213 | Supported (QUESTIONS.md ASSET-26) | Applied |
| F5 | D6: deleting a variant's override restores the parent's value | Factual | Step 8, line 175 | Supported by the newer Dev result; conflicts with our 2026-10-15 test (FB-075) | Applied |
| F6 | D8-D11: V3 has bulk product writes | Scope | Step 1, line 47 | Supported | Applied |
| F7 | D12: users and memberships | Scope | Keep on V1/V2 table, line 44 | Supported | Applied |
| F8 | D5: relationship directions | Factual | Keep on V1/V2 table, line 45 | Already aligned (routes held as `pending`) | Not changed |
| F9 | D4: removed fields | Factual | Not on this page | Not applicable | Not changed |
| F10 | D7: quotas | Factual | Step 1, line 47 | Already aligned | Not changed |
| F11 | D13: auth-context | Scope | Not on this page | Not applicable (Authentication page) | Not changed |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1 | Step 7: "V3 returns the record in `data` on a create and on an update, and the body's shape changes:"; Update (PATCH) row: "`200` with `data` as an object holding the updated record, also for a PATCH on one field. For products, it has the same fields as a create"; "Code that reads `data[0]` from a V1 create or update has to read `data` instead. For products, neither response includes expanded relations, so read the record back where your code needs `categories` or `assets`." Accordion "Your code breaks after a successful update": "V3's PATCH returns `200` with the updated record in `data` as an object, not inside an array. Code that reads `data[0]`, or that expects expanded relations such as `categories` in the response, fails even though the write succeeded. Read `data` as an object, read the record back where you need its relations, and audit every place your V1 code branches on a write's status code or reads its body before you switch versions." | `fumadocs/upstream/openapi-v3.json` → `PATCH /api/v3/products/{identifier}` → `200` → `UpdateProductsResponse.data` → `ProductCreateOutputDto`; appendix → "Update a product" |
| F2 | Step 5 table: product-to-category link is `POST /api/v3/products/{identifier}/-/link/product-categorizations/product_category_id/{category_id}`, attribute-to-group link is `POST /api/v3/product-attribute-groups/{group_id}/-/link/product-attribute-groupings/product_attribute_definition_id/{attribute_id}`, each unlinked with "`DELETE` on the same route". Added: "For every link route, including an attribute's link to a family, and what a PATCH on one changes, see [Update and delete records](/reference/v3/updates-and-deletes#choose-a-method)." Asset-category rows unchanged. | `fumadocs/upstream/openapi-v3.json` → the `/-/link/product-categorizations/` and `/-/link/product-attribute-groupings/` paths; `fumadocs/upstream/visibility.yaml` |
| F3 | Step 4: `/api/v1/attributes/product` → `/api/v3/product-attribute-definitions` | `fumadocs/upstream/openapi-v3.json` → `paths['/api/v3/product-attribute-definitions']` |
| F4 | "V3 accepts `downloaded_from` or `content` only when the asset is created" and "with `POST /api/v3/assets` and a `downloaded_from` or `content`" | `fumadocs/upstream/openapi-v3.json` → `AssetCreateInputDto` (`downloaded_from`, `content`, `filename`, `alt_text`) |
| F5 | Step 8: "On a variant, deleting an override brings back the value it inherits from its parent." | Appendix → "Read and restore an inherited value" |
| F6 | "**Bulk product writes run as jobs in V3.** To create, update, or delete many products, send one batch to `/api/v3/-/bulk/products`. The `202` response holds a `bulk_job_id`, and the job's result counts the products that succeeded and failed. See [Update products in bulk and check the results](/guides/updating-products-in-bulk). Other resources have no bulk endpoints, so a large change to them is many single requests, paced under your [rate limit](/reference/v3/rate-limits)." | `fumadocs/upstream/supplements/product-bulks.json`, `bulk-jobs.json`; appendix → "Submit a bulk product update and check the outcome" |
| F7 | Keep on V1/V2 row is now "Searching API credentials \| `POST /api/v1/accounts/api-credentials/search` \| No equivalent. Managing keys in the Plytix dashboard doesn't replace searching them through the API". New Move to V3 row: "Listing and reading account users and memberships \| `GET /api/v3/users` and `GET /api/v3/memberships` list them for the current account, with lookups by ID. They're read-only and for account managers only: other callers get `403`" | `fumadocs/upstream/supplements/backend-accounts-v3.json`; David, Message 3: "restricted to account managers; other authenticated callers receive 403 Forbidden" |

#### Not changed

- **F8:** already aligned. The relationship routes are held as `pending` (decision of 2026-12-04), so "Not available yet" stays.
- **F9:** not applicable. The page lists none of the removed fields.
- **F10:** already aligned. The page states no quota and links to Rate limits.
- **F11:** not applicable. The auth-context link goes on the Authentication page (page 6 of the pass).

#### Flags

Added: none · Updated: FB-065 (this page uses the new path), FB-075 (raised again here) (details in [`feedback-flags.md`](feedback-flags.md)). The `downloaded_from` question is `fumadocs/overlays/QUESTIONS.md` → ASSET-26.

#### Follow-ups on other pages

- This page (step 5) and Endpoint mapping (lines 180-181) list the asset-category link routes, which are `pending` (ASSET-24, unchanged since October). Keep them, or ask Plytix to publish them.

#### Reply to David

```text
Thanks, David. I've updated the Migration overview (still staged):

- D2: step 7 and the "code breaks after a successful update" tip now say PATCH returns 200 with the updated record in data, as an object. For products it has the same fields as a create, so readers re-read the record only when they need relations such as categories.
- D3: the linking table in step 5 uses the new /-/link/ routes for product categories and attribute groups, and points to the full link table, which includes the family link.
- D6: step 8 now says deleting a variant's override brings back the parent's value.
- D8-D11: "Bulk writes aren't in V3 yet" is gone. The page now says bulk product writes run as jobs (202 with bulk_job_id) and links to the new bulk guide.
- D12: listing and reading users and memberships moved to the "Move these to V3" table, for account managers only, with 403 for other callers. Searching API credentials stays on V1.
- From the December 3 spec: attribute paths are now /api/v3/product-attribute-definitions, and asset uploads use downloaded_from instead of url.
- D5: no change. The relationship routes are still held from the public reference, so the page keeps "not available yet".
- D4 and D7 don't touch this page: it lists no removed fields and no quotas.

Open questions
- Is url still accepted on asset create, or only downloaded_from?
- The asset-to-category link routes (POST /assets/{id}/categories and its DELETE) are still marked pending on our side. Can they be published, or should the migration pages stop listing them?
```

### Run 2026-10-14

**Feedback from:** David, written review ("Required corrections" on authentication, legacy bulk, creation responses, and filters; "Technical claims requiring confirmation" 5-6; "Migration validation")
**Approved by the user:** all (F2 as Option A; X1-X3 not included)

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1 | Authentication: V1/V2 keep the current system, V3 model pending | Factual | Intro line 10; Prerequisites line 18; callout lines 51-53; step 2 lines 55-57; card line 229 | Supported | Applied |
| F2 | Bulk: not "gone from both"; distinguish legacy, availability, V3 contract | Factual | Step 1, lines 46-49 | Supported, conflicts with David's Bulk-draft instruction | Applied (Option A); FB-042 |
| F3 | Create responses: settle ID vs. full entity; shape per operation, array to object | Factual | Step 7, lines 161-174 | Supported (spec and live over internal docs) | Applied; FB-018 |
| F4a | `status=Review` isn't valid | Factual | Step 3, line 104 | Supported | Applied |
| F4b | Category filter should target `categories.id` | Factual | Step 3, lines 85, 95 | Supported by spec, untested live | Applied; FB-016 |
| F4c | Operators don't keep exactly the same meaning | Factual | Step 3, line 99 | Supported | Applied |
| F5 | Assets: replace vs. create vs. media-attribute assignment | Factual | Step 1 table, line 41; accordion, lines 218-220 | Supported | Applied |
| F6a | PATCH replaces the attributes map: example, concurrency, single-attribute | Factual | Step 8, line 180; accordion, line 203 | Claim confirmed live; caveat added | Applied; FB-019, FB-020 |
| F6b | Unrecognized filters silently ignored | Factual | Accordion, lines 194-196 | Page claim contradicted by live tests | Applied; FB-010 |
| F7 | Validation on stable test data, isolated write records | Structure | Step 9, lines 185-187 | Supported | Applied |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1 | Intro: "V1/V2 keep their current authentication, and V3 is moving to a new model whose details aren't published yet." Prerequisite: credentials "for the calls you keep on V1/V2". Callout "Keeping some calls on V1/V2": "don't assume one token covers both". Step 2 retitled "Plan authentication for each version" and rewritten; links to the V3 Authentication reference and Quickstart removed. Card: "the V1/V2 token flow, and the status of V3 authentication" | `migrating-to-v3/authentication-and-base-urls.mdx`; FB-001, FB-002 |
| F2 | "These are gone from both" block replaced by "Bulk writes aren't in V3 yet… Bulk endpoints are part of Plytix's V3 design (planned)", linking rate limits; hidden-draft link removed. Account search moved into the "Keep these on V1/V2" table: "Managing keys and users in the Plytix dashboard doesn't replace searching them through the API" | Bulk PDF; status map "Bulk operations"; no `bulk` path in the 2026-10-02 spec; `openapi_pimv1.json` tag `accounts`; Bulk-draft feedback |
| F3 | Step 7 intro and Create row: "`201` with `data` as an object holding the resource's creation representation… V1/V2 return the created record inside an array"; "Code that reads `data[0]`… has to read `data`"; link to Responses and updates. "PATCH recently changed to 204" callout removed | Spec `CreateProductsResponse.data` → `ProductCreateOutputDto`; quirk #84; `API V3.md:222` (ID only, lower trust) |
| F4a | `_or[0]status=Review` → `_or[0]status=Completed` | Spec `ProductStatus` enum |
| F4b | `categories[in]=<id>` → `categories.id[intersects]=<id>` (V3 tab and mapping table) | Spec `ProductOutputDto.categories` (array of category objects); October 8 PDF `categories.name=Shoes`; quirk #99 `categories.name[intersects]` |
| F4c | "Most operators change shape and keep their meaning… Missing fields, `null`, empty values, and negated operators are the exception…" with a link to Missing, null, and empty values; "For list fields such as `categories`, use `[intersects]` rather than `[in]`." | `filter-operators.mdx` § Missing, null, and empty values; FB-015, FB-016 |
| F5 | Asset link row: "No dedicated endpoint. V3 manages a product's assets through media and media gallery attributes… keep this call on V1 for now". Table intro: "They have no confirmed V3 equivalent today". Accordion: uploading a new asset works with `POST /api/v3/assets`; replacing a file stays on V1; attaching goes through media attributes (unconfirmed format). Title uses "V3" | Spec `ProductUpdateInputDto`, `AssetUpdateInputDto`; FB-006 |
| F6a | Step 8 bullet links the before-and-after example, gives the single-attribute path with a bare JSON value, and adds "V3 has no conditional write, so a change someone else makes between your read and your write is overwritten." Accordion: patch one at a time; read-merge-write only without concurrent editors | Quirks #85, #87; `responses-and-updates.mdx` § How PATCH treats the attributes map |
| F6b | Accordion retitled "A V3 search returns more records than the same V1 search"; unknown field returns `400 InvalidFieldError`, unknown operator `400 InvalidFilterOperator`; check `--globoff` and URL encoding | `config/api-testing.config.md` quirks #99, #116, 2026-10-13 retest |
| F7 | Step 9 retitled "Compare both versions on test data before cutting over": stable test dataset, fixed sort (`sku`), counts, fields, response shapes, relations, errors; writes on isolated test records | Feedback F7 |

#### Not changed

- **X1 (not from David):** line 127 says the SKU works as a product path identifier; live tests return `422` (quirks #14, #58). Offered, not approved.
- **X2 (not from David):** lines 153-155 suggest `curl -L --location-trusted` (FB-012). Offered, not approved.
- **X3 (not from David):** line 8 "usually ends up calling both versions". Offered, not approved.

#### Flags

Added: none · Resolved: none · Updated: FB-001, FB-002 (F1), FB-042 (F2), FB-018 (F3), FB-016 (F4b), FB-010 (F6b), FB-019, FB-020 (F6a) (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- `reference/v3/filtering-query-syntax.mdx` line 119: `status=Review` and `categories[in]`.
- This page: X1-X3 above.

#### Reply to David

```text
Thanks, David. I've updated Migrating to V3:

- Authentication: the introduction, prerequisites, callout, step 2, and the Authentication and base URLs card now say V1/V2 keep the current flow and V3 is moving to a new model whose details aren't published yet. Nothing says credentials, roles, or refresh logic carry over to V3.
- Legacy bulk operations: the "gone from both" section is gone. The page now says the current V3 contract has no bulk endpoints and that bulk is planned in the V3 design. Following your note on the Bulk draft, it doesn't describe the legacy Bulk API. Account search moved into the "keep on V1/V2" table, since it's documented in V1.
- Creation responses: the page now follows the October 2 OpenAPI and our live tests: a create returns 201 with data as an object holding the creation representation, without expanded relations for products, and code that read data[0] in V1 has to read data. The "keeps working" claim and the full-entity callout are gone. PATCH and DELETE stay at 204 with no body.
- Filter examples and semantics: status=Review is now status=Completed, the category filter uses categories.id[intersects], and the page now points out that missing, null, and empty values and negated operators need separate handling, with a link to the filter operators page.
- 5. Assets: replacing an existing asset's file, uploading a new asset with url or content, and assigning assets through media and media gallery attributes are now separate. The troubleshooting entry no longer suggests uploads are unavailable in V3.
- 6. Attribute updates: the claim stays, because our live test confirmed it, and the page now links the before-and-after example, shows the single-attribute PATCH, and explains that read-merge-write can overwrite concurrent changes.
- 6. Invalid filters: removed. Our live tests show an unknown filter field returns 400 InvalidFieldError and an unknown operator returns 400 InvalidFilterOperator, so the troubleshooting entry now says that.
- Migration validation: step 9 now compares reads on a stable test dataset with a fixed sort, covering counts, fields, response shapes, relations, and errors, and tests writes on isolated records.

Open questions:
- Should migration pages mention the legacy V1 Bulk API at all, given your note on the Bulk draft to remove it from migration comparisons?
- Is the creation representation (the record without expanded relations) the final create response, or will creates move to the ID-only response in the internal documentation?
- Does categories.id[intersects]=<id> match products in a category the same way V1's categories "in" filter does?
- Is replacing the whole attributes map on PATCH intended, and does the single-attribute PATCH take a bare JSON value for every attribute type?
```

---

## Plytix MCP

**Page:** `fumadocs/content/docs/guides/mcp/overview.mdx` · **Page type:** Concept overview plus five child pages. Moved on 2026-11-06 from `guides/platform-mcp/` (`index.mdx`, `connect.mdx`, `capabilities-and-permissions.mdx`, `example-workflows.mdx`, `troubleshooting.mdx`, `changelog.mdx`; split into six pages on 2026-11-04) to `guides/mcp/` (`overview.mdx`, `quickstart.mdx`, `tools.mdx`, and the same last three), served at `/mcp/**`.

### Run 2026-12-07

Item 9 of a multi-page run, already aligned (no change); see [API V3 beta: answers to the December questions](#api-v3-beta-answers-to-the-december-questions-multi-page).

### Run 2026-12-04 (2)

**Feedback from:** David, December plan message, item 3 (D15), follow-ups from Run 2026-12-04 on the other MCP pages. Pages: `overview.mdx` (Concept), `troubleshooting.mdx` (Reference), and `fumadocs/app/llms.txt/route.ts` (the `llms.txt` summary for AI tools).
**Approved by the user:** all (O1, T1, L1).

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| O1 | "the Studio steps don't apply to Copilot Chat" | Factual | Overview, Connect your AI assistant card (line 45) | Supported | Applied |
| T1 | Same | Factual | Troubleshooting, Connect your AI assistant card (line 38) | Supported | Applied |
| L1 | Same | Factual | `app/llms.txt/route.ts` line 10 | Supported | Applied |
| (none) | Same | Factual | Capabilities and permissions, line 49 | Already aligned ("Copilot Studio lets you choose…") | No change |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| O1 | Card: "Add the Plytix MCP to Claude, ChatGPT, or Microsoft Copilot Studio, authorize it, and check the connection." | `2026-12-04-david-december-update.md` → "the Studio steps don't apply to Copilot Chat" |
| T1 | Same card text as O1 | Same |
| L1 | `llms.txt` summary: "connect Claude, ChatGPT, or Microsoft Copilot Studio to a Plytix account." | Same |

#### Not changed

- `quickstart.mdx` line 122 keeps **Make agent available in Microsoft Copilot**: it's Microsoft's label in Copilot Studio.

#### Flags

None added or resolved.

#### Follow-ups on other pages

- Still open from 2026-11-24: whether the Overview and Troubleshooting cards should name all eight clients, now that the Quickstart covers them.

#### Reply to David

```text
Also on item 3: the Overview and Troubleshooting pages, and the llms.txt summary that AI tools read, now say Microsoft Copilot Studio instead of Microsoft Copilot, to match Connect your AI assistant.
```

### Run 2026-12-04

**Feedback from:** David, December plan message, item 3 ("Close out the MCP docs"), saved as `materials/project-references/brief/2026-12-04-david-december-update.md` (item D15). Page: `fumadocs/content/docs/guides/mcp/quickstart.mdx` (How-to). The same message's other MCP items (D16 change-history note, held until the December 14 rollout; D17 main and deploy commit) and its API V3 items are handled in separate runs.
**Approved by the user:** all (F1, F2).

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1 | "Keep Copilot Studio separate from Microsoft 365 Copilot Chat" | Structure | Microsoft Copilot Studio, prerequisites (line 106) | Supported (consistent with David's 23 Nov answer A1: Studio, then publish to Microsoft 365 Copilot and Teams) | Applied |
| F2 | "the Studio steps don't apply to Copilot Chat" | Factual | Prerequisites (line 16) | Supported | Applied |
| F3 | "Core is checking whether we can support the custom federated connector's OAuth requirements" | Question | Not on the page | Unverifiable | Flagged, FB-073 |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1 | Copilot Studio prerequisites, after "…available in Microsoft 365 Copilot and Teams.": "These steps are for Copilot Studio agents. They don't apply to Microsoft 365 Copilot Chat, and connecting Copilot Chat to the Plytix MCP directly isn't supported yet." | `2026-12-04-david-december-update.md` → "Keep Copilot Studio separate from Microsoft 365 Copilot Chat: the Studio steps don't apply to Copilot Chat" |
| F2 | Prerequisites: "such as Claude, ChatGPT, or Microsoft Copilot." → "such as Claude, ChatGPT, or Microsoft Copilot Studio." | Same |

#### Not changed

- **F3:** a status from Plytix Core, not page content. Logged as FB-073 so the page can change if Copilot Chat becomes supported.
- The Studio publish steps (Microsoft 365 Copilot and Teams channel) stay: they publish a Studio agent, which David's 23 Nov answer asked for.
- "Copilot Chat" in the VS Code section (line 236) is GitHub Copilot Chat in VS Code, not Microsoft 365 Copilot Chat. No change.

#### Flags

Added: FB-073 (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- `overview.mdx` line 45, `troubleshooting.mdx` line 38, `tools.mdx` line 49, `fumadocs/app/llms.txt/route.ts` line 10: "Microsoft Copilot" → "Microsoft Copilot Studio" (done in Run 2026-12-04 (2)).
- Change-history note (D16): draft in `internal-drafts/guides/mcp/change-history.md`, held until Plytix confirms the December 14 production rollout.

#### Reply to David

```text
Thanks, David. On item 3, Copilot Studio vs Microsoft 365 Copilot Chat, I've updated Connect your AI assistant:

- The Copilot Studio section now says its steps are for Copilot Studio agents, that they don't apply to Microsoft 365 Copilot Chat, and that connecting Copilot Chat to the Plytix MCP directly isn't supported yet. The steps to publish a Studio agent to Microsoft 365 Copilot and Teams stay.
- The page's prerequisites now name Microsoft Copilot Studio instead of Microsoft Copilot.

Open question:
- Could you let us know what Core decides about the federated connector's OAuth requirements? If Copilot Chat becomes supported, we'll need to know who sets up the connector (a Microsoft 365 admin or each user) and whether there are Plytix-side settings.
```

### Run 2026-12-01

**Feedback from:** David, written answers to our six questions of 24 Nov 2026 (attribute definitions, Umami, asset URLs, Dev access, MCP clients, Other MCP clients and ChatGPT). Cross-page run, logged here: also touches Export your full catalog (`exporting-your-full-catalog.mdx`, How-to), the assets overlay, and Endpoint mapping (flag only). He also asked for "a direct link to each MCP client's setup" to share with beta users.
**Approved by the user:** all (F2a, F2b, F3a, F3b, F3c, F5/F6 FLAG comment, F7).

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1 | Hold the `/product-attribute-definitions` rename until Core confirms the item routes and shares the updated spec | Scope | Endpoint mapping, 12 reference pages, overlays | Supported | Not changed (held), FB-065 |
| F2 | Remove `data-host-url`; keep the Cloud script and website ID; confirm a pageview after deploy | Scope | `fumadocs/.env.production` line 8; `UMAMI-SETUP.md` | Supported | Applied; post-deploy check is a follow-up |
| F3 | Keep using the URL from the asset lookup or search; don't call it permanent; replacing keeps the URL, renaming changes it | Factual | Export your full catalog, Download the asset files step 2 (line 125); assets overlay | Supported (help center `rename-a-file.md` line 26, `replace-a-file.md` line 11) | Applied |
| F4 | Send the timestamp of one failed key exchange and the Dev account name by DM | Question | n/a | n/a | Retested: `401` at 2026-12-01 16:58:30 UTC; DM drafted |
| F5 | No beta setup steps or screenshots for Codex, Cursor, VS Code; two Perplexity clients, no info; wants a direct link per client | Question | Quickstart | Already aligned (anchors and jump list) | FLAG comment updated; links in reply |
| F6 | Other MCP clients: direct remote connection only, no `mcp-remote` | Scope | Quickstart, Other MCP clients | Already aligned | No change |
| F7 | ChatGPT: show setup on the web and mention the workspace permissions required | Scope | Quickstart, ChatGPT prerequisites (line 135) | Supported (developers.openai.com/api/docs/guides/custom-mcp-server, read 2026-12-01) | Applied |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F2a | `NEXT_PUBLIC_UMAMI_HOST_URL=https://docs.plytix.com` removed from `fumadocs/.env.production`, with a comment pointing to FB-067. `app/layout.tsx` unchanged (it omits the attribute when the variable is unset) | David, answer 2 |
| F2b | `UMAMI-SETUP.md`: snippet without `data-host-url`, table shows "Not set", the FB-067 open question replaced by the decision, a post-deploy check, and the staging question (FB-072); step 2 says to leave the variable unset; step 3 expects the `POST` at `https://cloud.umami.is/api/send` | David, answer 2 |
| F3a | Export your full catalog, step 2 adds: "Read `url` from Get an asset or Search assets each time you export, rather than reusing an address you saved earlier. Renaming an asset changes its `url`, while replacing its file keeps it." | David, answer 3; `materials/help-center/rename-a-file.md` → "The URL of the asset will also update to match the asset's new name."; `replace-a-file.md` → "will keep its name, URL, and link to any products" |
| F3b | `overlays/schemas/assets.yaml`, `AssetOutputDto.url`: "Address of the file. Renaming the asset changes it; replacing the file keeps it. Request it without your access token, …". `npm run api:build` run; `openapi.json` changed on that line only | Same as F3a |
| F3c | Export guide FLAG comment: rename/replace answer recorded; still open: expiry and expanded `assets` | David, answer 3 |
| F5/F6 | Quickstart FLAG comment records David's 1 Dec answers (no beta materials, Perplexity unconfirmed, no `mcp-remote`, ChatGPT on the web) | David, answers 5 and 6 |
| F7 | ChatGPT prerequisites now: "ChatGPT on the web, on a plan and workspace that allow custom MCP servers. Your workspace's permissions and security restrictions, including Lockdown, control whether you can add and use a custom MCP server. If you don't see **Add custom MCP server**, ask your workspace admin to check these settings. For plan details, see OpenAI's guide linked at the end of this section." The unsourced "only admins and owners" sentence is removed | OpenAI guide → "Access: Use ChatGPT on the web. Workspace permissions and security restrictions, including Lockdown, apply to adding and using custom MCP servers." |

#### Not changed

- **F1:** held at David's request; the docs keep `/api/v3/product-attributes`.
- **F4:** not a docs change. Key exchange retested on 2026-12-01: `POST https://auth.dev.plytix.com/auth/api/get-token` → `401 "Bad api_key or api_password: Query did not throw any results"` at 16:58:30 UTC (13:58:30 UTC−3), account "David's Dev Account" (`6a38f5a5b22478f30bfd755c`, user `TestDH`).
- **F5, F6:** already aligned.

#### Flags

Resolved: FB-067, FB-070, FB-071 · Updated (still open): FB-065, FB-066, FB-068, FB-069 · Added: FB-072 (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- After the production deploy: open a page on `docs.plytix.com` and confirm the pageview appears in Umami Cloud.
- Earlier follow-ups from the 2026-11-24 run (card text on `overview.mdx` and `troubleshooting.mdx`, `tools.mdx` line 49) are still open.

#### Reply to David

```text
Thanks, David. Here's what I changed based on your answers:

1. Attribute definitions: on hold. The docs keep /api/v3/product-attributes until you've confirmed the item routes with Core and shared the updated spec.
2. Umami: data-host-url is removed. The site keeps the Umami Cloud script and the same website ID, so pageviews go to Umami's default endpoint. After the next production deploy, I'll open a page on docs.plytix.com and confirm the pageview shows up in Umami.
3. Asset URLs: the export guide still uses the url from Get an asset or Search assets and doesn't call it permanent. It now tells readers to read url each time they export, because renaming an asset changes it and replacing the file keeps it. The same note is on the url field in the API reference.
4. Dev access: I'll send you the timestamp and account name by DM.
5. MCP clients: no changes for now. We'll test each client section against production ourselves. Direct links to each client's setup:
   - Claude Desktop: https://docs.plytix.com/mcp/quickstart#claude-desktop
   - Claude Code: https://docs.plytix.com/mcp/quickstart#claude-code
   - Microsoft Copilot Studio: https://docs.plytix.com/mcp/quickstart#microsoft-copilot-studio
   - ChatGPT: https://docs.plytix.com/mcp/quickstart#chatgpt
   - Codex: https://docs.plytix.com/mcp/quickstart#codex
   - Cursor: https://docs.plytix.com/mcp/quickstart#cursor
   - Perplexity: https://docs.plytix.com/mcp/quickstart#perplexity
   - VS Code: https://docs.plytix.com/mcp/quickstart#vs-code
   - Other MCP clients: https://docs.plytix.com/mcp/quickstart#other-mcp-clients
6. Other MCP clients and ChatGPT: Other MCP clients already covers only the direct remote connection, without mcp-remote. The ChatGPT section covers the web, and its prerequisites now say that workspace permissions and security restrictions, including Lockdown, control who can add a custom MCP server. If the option is missing, readers are told to ask their workspace admin.

Open question:
- Staging and preview builds use the same Umami website ID, so their pageviews count with production. Should we limit tracking to docs.plytix.com?
```

### Run 2026-11-24

**Feedback from:** David, Slack message following the 17 Nov 2026 staging audit (finding STG-001, MCP: "The initial Quickstart HTML omits the ChatGPT and Copilot setup instructions that appear after client interaction"). He listed the clients used in the beta by usage (Claude Desktop, Claude Code, Microsoft Copilot Studio, ChatGPT, Codex, Cursor, Perplexity, VS Code) and pointed to Notion's connection guide (developers.notion.com/guides/mcp/get-started-with-mcp) as the model: every client on the page without a selector, links that jump to each block, and an "Other MCP clients" section. Page: `fumadocs/content/docs/guides/mcp/quickstart.mdx` (How-to).
**Approved by the user:** all (F1-F9). The `mcp-remote` fallback was not proposed and is flagged (FB-070).

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1 | No selector; everything loads without interaction; selecting a client jumps to its block (audit STG-001 MCP) | Structure / flow | `<Tabs>`, lines 37-120 | Supported (audit; style guide "more than four H3s" rule) | Applied |
| F2 | Clients sorted by beta usage | Scope | `<Tabs>` | Supported | Applied |
| F3 | Claude Code | Scope | Missing | Supported by vendor docs; untested with Plytix | Applied, FB-068 |
| F4 | Codex | Scope | Missing | Supported by vendor docs and Notion's page; untested | Applied, FB-068 |
| F5 | Cursor | Scope | Missing | Supported by vendor docs; untested | Applied, FB-068 |
| F6 | Perplexity | Scope | Missing | Supported by vendor docs; untested; known DCR issue | Applied, FB-068, FB-069 |
| F7 | VS Code | Scope | Missing | Supported by vendor docs; untested | Applied, FB-068 |
| F8 | "Other MCP Clients" with general instructions | Scope | Missing | Supported | Applied without the `mcp-remote` fallback, FB-070 |
| F9 | Follow-on wording (description, intro, "tabs below", Verify step 1, FLAG) | Consistency | Lines 4, 9, 16, 72, 126, FLAG | Supported | Applied |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1 | `<Tabs>` removed. `## Add the Plytix MCP to your AI application` now has a lead-in sentence, a bulleted list of anchor links to each client, and one H3 per client, all visible in the initial HTML. Bulleted list used instead of Notion's cards, per the style guide | Audit CSV, STG-001 (MCP); `style-guide.md` line 128; Notion guide |
| F2 | H3 order: Claude Desktop, Claude Code, Microsoft Copilot Studio, ChatGPT, Codex, Cursor, Perplexity, VS Code, Other MCP clients. The Claude tab became "Claude Desktop" (adds "Both use the same connectors, so you only add Plytix once."); "Microsoft Copilot" became "Microsoft Copilot Studio". Existing step content unchanged | David's message, 2026-11-24 |
| F3 | Claude Code: `claude mcp add --transport http plytix https://pim.plytix.com/mcp`, `--scope user`/`project` options, `/mcp` browser sign-in, verify with `claude mcp list`, **Clear authentication**, `claude mcp logout` then `claude mcp remove`; notes that claude.ai connectors are available automatically | code.claude.com/docs/en/mcp (checked 2026-11-24) |
| F4 | Codex: `[mcp_servers.plytix]` + `url` in `~/.codex/config.toml` (or trusted project `.codex/config.toml`), `codex mcp login plytix`, verify with `codex mcp list` or `/mcp`, remove by deleting the table | developers.openai.com/codex/mcp and config reference → `mcp_servers.<id>.url`; Notion guide; tool inventory prefix `mcp__codex_apps__plytix_mcp_` |
| F5 | Cursor: `mcpServers.plytix.url` in `~/.cursor/mcp.json` or `.cursor/mcp.json`, sign in from **Customize**, approval per tool call, toggle off or remove in **Customize** | cursor.com/docs/context/mcp (checked 2026-11-24) |
| F6 | Perplexity: Pro, Max, or Enterprise; **Plugins** > **Add custom** > **Add MCP connector** > **Remote**, **Name**, **MCP server URL**, **Advanced** (OAuth, Streamable HTTP), risk check box, **Add**, select the card to sign in; verify **Connected** under **Plugins** > **Installed**; **Disconnect** | Perplexity help center 13915507, 2026100701, 2026091802; changelog 2026-03-12 |
| F7 | VS Code: **MCP: Add Server** > **HTTP (HTTP or Server-Sent Events)**, URL, ID `plytix`, **Global**, sign in or **Authenticate**; verify with **MCP: List Servers** and an expanded tool call; disable or **Uninstall** in **Chat: Open Customizations** > **MCP Servers** | code.visualstudio.com/docs/copilot/customization/mcp-servers (dated 2026-11-18) |
| F8 | Other MCP clients: settings table (Streamable HTTP, server URL, OAuth), JSON template with `"type": "http"`, sign-in and verify pointer | Notion guide, "Other MCP clients" |
| F9 | Description now "Connect Claude, ChatGPT, Copilot Studio, Cursor, or another MCP client to your Plytix account with the Plytix MCP, then authorize it and test it." (145 characters); intro names all eight clients; "in the tabs below" → "in your application's section below"; ChatGPT "end of this tab" → "end of this section"; Verify step 1 → "Your application's section above says where to find it."; in-page FLAG extended to the new sections and their test points | Consequence of F1-F8 |

#### Not changed

- Audit STG-001 "Retain keyboard access to the client tabs": not applicable, the tabs are gone and the jump links are plain anchors.
- ChatGPT section stays "ChatGPT on the web" (OpenAI documents adding the server on the web only), FB-071.
- `mcp-remote` stdio fallback from Notion's page: not added, needs Plytix approval, FB-070.
- Gemini: not in David's list; the brief says add it only after testing.

#### Flags

Added: FB-068, FB-069, FB-070, FB-071 (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- `overview.mdx` line 45 and `troubleshooting.mdx` line 38: card text still says "Claude, ChatGPT, or Microsoft Copilot".
- `tools.mdx` line 49: tool controls described for three clients only.
- `troubleshooting.mdx`: consider a "My client isn't listed" accordion pointing to Other MCP clients.

#### Reply to David

```text
Thanks, David. I've updated the Connect your AI assistant page (/mcp/quickstart) following Notion's pattern:

- No selector: every client's setup is on the page from the first load, with a list of links at the top that jumps to each one. This also covers the audit's MCP Quickstart finding.
- Clients follow your usage order: Claude Desktop, Claude Code, Microsoft Copilot Studio, ChatGPT, Codex, Cursor, Perplexity, and VS Code.
- New sections for Claude Code, Codex, Cursor, Perplexity, and VS Code, each with prerequisites, connection steps, a verification check, and how to remove the connection. The Claude Code section also notes that a connector added in Claude Desktop shows up there automatically.
- New "Other MCP clients" section with the transport, server URL, OAuth setting, and a JSON template for any client that isn't listed.

The new sections follow each vendor's official docs. We'll test them against production and adjust any labels that differ.

Open questions:
1. Did your beta users share setup steps or screenshots for any of these clients, especially Codex, Cursor, and VS Code? That would help us match the exact labels.
2. Have beta users connected Perplexity successfully? Perplexity has a reported sign-in issue with servers that don't return a client secret during registration.
3. Notion also suggests a third-party package (mcp-remote) for clients that only support local servers. Should we recommend it for Plytix, or leave those clients out?
4. Do ChatGPT users add Plytix from the desktop app, or on the web first? Our ChatGPT section covers the web, which is what OpenAI documents.
```

### Run 2026-11-16

**Feedback from:** David, Slack, answers to our five open questions (V3 token permissions, the "beta" tab label, MCP roles, ChatGPT removal, PM-54), plus three updates (MCP live in production, add Microsoft Copilot, Umami Cloud). Logged under Plytix MCP because most items are here; F1, F2, and F5 touch the hidden V3 Authentication, Filter operators, and Filtering and Query Syntax pages, and U3 the site setup files.
**Approved by the user:** all (plan approved). Copilot tab scoped to Copilot Studio; production testing left as a follow-up.

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1 | asset-lists → Assets, product-attribute-groups → Attributes, product-relationship-types → Relationships | Factual | `reference/v3/authentication.mdx`, Permissions, line 46 | Supported on David's authority (the spec has no permission model) | Applied |
| F2 | "beta" is a temporary tag; the tab is "API v3" | Factual | `reference/v3/authentication.mdx` (5 mentions) | Already aligned | No change; memory note updated |
| F3 | MCP respects Plytix plan and user-permission checks; no writes beyond Plytix permissions | Factual | `mcp/tools.mdx` Permissions; `mcp/quickstart.mdx` Prerequisites | Supported | Applied, FB-054 resolved |
| F4 | ChatGPT removal: Plugins > Personal > three dots > Uninstall (screenshot) | Factual | `mcp/quickstart.mdx`, ChatGPT tab | Supported (screenshot) | Applied, FB-064 resolved (personal plugins) |
| F5 | Plain `[contains]` needs the same escaping (Dev tests, October 19) | Factual | `guides/migrating-to-v3/filter-operators.mdx` line 48; `reference/v3/filtering-and-search.mdx` line 91 | Supported | Applied, FB-045 resolved |
| U1 | MCP live in production as Beta, active on our account | Context | — | — | No page change; FB-057 updated, production test added to follow-ups |
| U2 | Add Microsoft Copilot to "Connect your AI assistant" | Scope | `mcp/quickstart.mdx`; cards on `overview.mdx`, `troubleshooting.mdx`; `tools.mdx` line 47 | Supported by Microsoft Learn (Copilot Studio pages, checked 2026-11-16) | Applied, untested |
| U3 | Umami Cloud instead of self-hosted | Config | `fumadocs/UMAMI-SETUP.md`, `.env.example`, `README.md` | — | Applied |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1 | Permissions: "Some endpoints fall under a related permission: **Assets** covers asset lists, **Attributes** covers product attribute groups, and **Relationships** covers product relationship types." | David, Slack 16 Nov |
| F3 | `tools.mdx`: "depends on four things", new first bullet "**Your Plytix plan and user permissions.** The Plytix MCP applies the same checks as Plytix, so your assistant can't make a change your Plytix user isn't allowed to make, even when the tool is turned on in your AI application."; the "Plytix controls" sentence now says Plytix checks every tool call against plan, user permissions, and the access granted at sign-in; FB-054 line in the FLAG marked resolved. `quickstart.mdx`: new prerequisite "A Plytix user account to sign in with. Your assistant works within that user's Plytix plan and permissions, so it can't make changes your Plytix user isn't allowed to make."; FB-054 FLAG removed. | David, Slack 16 Nov |
| F4 | ChatGPT tab: "To remove the connection, go to **Plugins** > **Personal**, open the three-dot menu on the **Plytix** plugin, and select **Uninstall**." FB-064 FLAG removed. | David, Slack 16 Nov, with screenshot |
| F5 | Filter operators: "`[contains]` and `[contains:ignorecase]` treat some punctuation as pattern syntax ... To match punctuation literally with either operator, put one backslash before it"; FLAG removed. Filtering and Query Syntax: "Both `contains` operators treat some punctuation, such as `.` and `+`, as pattern syntax. To match it literally, put one backslash before it, such as `A\.B` for a literal dot. In a JSON string, write `"A\\.B"`." | David, Slack 16 Nov |
| U2 | New **Microsoft Copilot** tab (Copilot Studio): requirements (subscription to publish, generative orchestration, org policies); 7 steps to add Plytix as an MCP tool (**Tools** > **Add a tool** > **New tool** > **Model Context Protocol**, **OAuth 2.0** with **Dynamic discovery**, **Create a new connection**, **Add to agent**); 4 steps to publish to the **Microsoft 365 and Microsoft Teams** channel; per-user connection card; **Allow all** tool toggles and the 24-hour refresh; removal with **Delete** from the agent's **Tools** page; link to Microsoft's guide. Description, intro, prerequisites, and the verify step now name Microsoft Copilot; the untested-flows FLAG lists the Copilot checks. "Claude, ChatGPT, or Microsoft Copilot" on the Overview and Troubleshooting cards; `tools.mdx` adds "Copilot Studio lets you choose which Plytix tools an agent can use." | learn.microsoft.com/en-us/microsoft-copilot-studio/: `mcp-add-existing-server-to-agent`, `agent-extend-action-mcp`, `mcp-add-components-to-agent`, `mcp-troubleshooting`, `publication-fundamentals-publish-channels`, `publication-add-bot-to-microsoft-teams`, `configure-enduser-authentication`, `add-tools-custom-agent`, `requirements-licensing-subscriptions` |
| U3 | `UMAMI-SETUP.md` rewritten for Umami Cloud (add the website, copy `src` and `data-website-id` from **Tracking code**, build-time env vars, verify, `data-domains`, cookieless note); `.env.example` comment and example `src` point at Umami Cloud; README line 56 says Umami Cloud. `app/layout.tsx` unchanged. | docs.umami.is (introduction, cloud, add-a-website, collect-data, tracker-configuration). The docs don't state the Cloud script URL, so the setup says to copy it from the dashboard. |

Checks: `npm run build` passes; no em dashes, banned words, or lowercase version names in the changed prose; Quickstart description is 151 characters.

#### Not changed

- **F2:** the page already uses **API v3**; the "beta" tag is temporary.
- **U1:** no page change. Production tests need the user's logged-in accounts, so they're a follow-up.

#### Flags

Resolved: FB-045, FB-054, FB-064 · Updated: FB-057 (production live) (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- Test all three Connect tabs against `https://pim.plytix.com/mcp`: ChatGPT workspace-plugin removal, Copilot Studio Dynamic discovery, deleting the Copilot tool, Teams sign-in (Microsoft notes Teams may need single sign-on setup). Then check the release tool list (FB-056), add screenshots, and remove the untested-flows FLAG.
- Umami: set `NEXT_PUBLIC_UMAMI_SRC` and `NEXT_PUBLIC_UMAMI_WEBSITE_ID` in the production deploy once Plytix shares the tracking code.

#### Reply to David

```text
Thanks, David. Here's where each one landed:

1. Token permissions: the Authentication page now says Assets covers asset lists, Attributes covers product attribute groups, and Relationships covers product relationship types.
2. API v3 tab: no change needed, the page already calls it the API v3 tab.
3. MCP permissions: Capabilities and permissions now says the MCP applies your Plytix plan and user permissions, so the assistant can't make changes your Plytix user isn't allowed to make. Connect your AI assistant lists a Plytix user account as a prerequisite with the same note.
4. ChatGPT removal: yes, that's what we meant, thanks. The ChatGPT tab now ends with Plugins > Personal > three-dot menu > Uninstall.
5. PM-54: Filter operators now says both [contains] and [contains:ignorecase] need the backslash escape, and the Filtering reference has a short note too. Both are ready for the V3 release.

Updates
- MCP in production: thanks. We'll test the Claude, ChatGPT, and Copilot steps against production and add screenshots.
- Microsoft Copilot: Connect your AI assistant has a new Microsoft Copilot tab. It covers Copilot Studio: add Plytix as an MCP tool to an agent, then publish the agent to Microsoft 365 Copilot and Teams. It follows Microsoft's docs, and we'll confirm it in our production test.
- Umami: we've updated the site's setup notes for Umami Cloud. Once your team adds the website, share the script URL and website ID from its tracking code and we'll turn it on in the next deploy.

Open question
- Is Copilot Studio the Copilot you had in mind, or do your customers use a different one?
```

### Run 2026-11-09 (2)

**Feedback from:** David, Slack, 9 Nov 2026 8:27, answering our six open questions (MCP-028 permissions, `/docs` links, V3 spec source, product relationships visibility, PM-51, PM-54). Logged under Plytix MCP because the thread started there; items 3-6 touch the V3 spec pipeline, `openapi-v1v2.json`, and the hidden Filter operators page.
**Approved by the user:** all (F4, F5, F6). F1 held until the new OAuth screen is live; F3 waits for the October 27 spec file.

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1 | MCP-028 wording; "OAuth permissions screen improved: users can choose which scopes to grant", deploying today or tomorrow | Factual | `tools.mdx` Permissions; Quickstart sign-in steps | Wording already aligned (Run 2026-11-09); scope selection not live yet | Held, FB-058 updated with ready wording |
| F2 | "Please keep the redirects in place." | Question | `redirects.json` | Already aligned | No change, FB-060 resolved |
| F3 | "use the spec snapshot we shared on October 27 as the build input"; auth and production URL still open | Scope | `upstream/`, OAS-3 | Blocked: no October 27 file in the repo (newest is `openapi_pimv3_20261019`, received October 23) | Waiting on the file; OAS-3 response recorded |
| F4 | "The endpoints public in the latest spec should be the one public." | Scope | `upstream/visibility.yaml` lines 187-198, REL-23 | Supported | Applied, then reverted: `api:build` failed (see Not changed) |
| F5 | PM-51: remove `pagination.count` and `pagination.total_count` from the V1 request example | Factual | `openapi-v1v2.json`, `POST /api/v1/attributes/product/search`, `search-by-type` | Supported: the request schema already declares only `page`, `page_size`, `order` | Applied, FB-059 resolved |
| F6 | PM-54: ASCII `!in` recipe; `A\.B` and `A\+B` escapes for `contains:ignorecase` | Factual | `guides/migrating-to-v3/filter-operators.mdx` lines 48-66 (hidden until V3 ships) | Supported: Plytix's Dev tests; `[lower]` is in the spec's filter example (`label[lower][contains:ignorecase]`) | Applied, FB-044 resolved, FB-045 narrowed |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F5 | `search-by-type` request example: `"pagination": {"order": null, "page": 1, "page_size": 25}` (`count` and `total_count` removed). Response examples unchanged. | David, Slack 9 Nov; operation request schema |
| F6 | Punctuation paragraph gains: "To match punctuation literally, put one backslash before it: send `A\.B` for a literal dot and `A\+B` for a literal plus. The filter value contains that one backslash before URL encoding, so in a JSON string you write `"A\\.B"` and `"A\\+B"`." FLAG narrowed to plain `[contains]`. | David, Slack 9 Nov |
| F6 | `!in` paragraph replaced: "For ASCII text, lowercase the field with `[lower]` and keep records with no value in the same OR group:" plus `_or[0]attributes.<text_label>[lower][!in]=alphabeta&_or[0]attributes.<text_label>[!exists]=true`, the Dev result (excluded `AlphaBeta`, `alphabeta`; kept `Other` and a product with no value), and the ASCII-only scope (`ÉCOLE`, `école`). FB-044 FLAG removed. | David, Slack 9 Nov; `upstream/openapi-v3.json` filter example |

Checks: `openapi-v1v2.json` parses; `npm run api:check` passes ("Generated files match a fresh build"); no em dashes or lowercase version names in the added prose.

#### Not changed

- **F4:** setting the 11 product-relationship-types operations to `public` made `api:build` fail with 7 blocking content errors: 6 operations have no description, and `GET /api/v3/product-relationship-types/{identifier}/{path}` 200 has no schema or example. Nothing was written. `visibility.yaml` is back to `pending`, with a comment recording David's answer; `ops/relationships.yaml` has no actions since the 2026-10-19 spec. Publishing them needs reference descriptions (Writer work, ideally with `endpoint-tester` runs, since these routes are untested).
- **F1:** the page doesn't describe scope selection until the new screen is live and tested.
- **F3:** no file to take in yet.

#### Flags

Resolved: FB-044, FB-059, FB-060 · Updated: FB-045 (now only plain `[contains]`), FB-058 · `overlays/QUESTIONS.md`: OAS-3 and REL-23 responses recorded (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- `overlays/ops/relationships.yaml`: describe the 11 product-relationship-types operations, then set them to `public` in `visibility.yaml` in the same change.
- Save the October 27 spec snapshot and run `npm run api:intake -- <file>`; re-check REL-23 against it.
- `tools.mdx` and `quickstart.mdx`: apply the FB-058 scope wording once the new OAuth screen is live.

#### Reply to David

```text
Thanks, David. Here's where each one landed:

1. MCP-028: your wording is already on the Capabilities and permissions page. Once the new OAuth screen with scope selection is live, we'll test it and update the sign-in steps to say users choose which scopes to grant.
2. /docs links: no change, the redirects stay in place.
3. OpenAPI spec: we'll switch the build to the October 27 snapshot as soon as we've saved it in our repo, and keep the automated download off until the auth method and production URL are settled.
4. Product relationships: noted, all 11 product-relationship-types endpoints will be public. Our build needs a description for each before it publishes them, so we'll write those as part of the V3 phase.
5. PM-51: done, count and total_count are out of the Search by type request example.
6. PM-54: the !in recipe, scoped to ASCII, and the A\.B and A\+B escapes are now on the Filter operators page, ready for the V3 release.

Open question
- Does plain [contains] need the same backslash escaping as [contains:ignorecase]?
```

### Run 2026-11-09

**Feedback from:** David, Slack, 9 Nov 2026 8:14, with Plytix Core's answers on MCP-028, MCP-034, and MCP-018 (the questions held in the 2026-11-06 runs). Also used: Claude's "Get started with custom connectors using remote MCP" help article, and OpenAI's custom MCP server guide and plugin deploy page (all checked 2026-11-09; OpenAI's Help Center returned 403).
**Approved by the user:** all (F1, F2, F3a). F3b wasn't a proposed correction, so it stays flagged.

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1 | MCP-028: "The AI app controls whether it asks the user to approve a tool call. Plytix controls what the connection is authorized to do." Plus proposed wording; OAuth permissions and user roles still to be verified | Factual | `tools.mdx`, Permissions, line 47 and FLAG | Supported (Core, via David) | Applied |
| F2 | MCP-034: "use a standalone product in the example and say that saving updates the description value for that SKU. In Plytix, variants can inherit the parent's description depending on the product family's settings." | Factual | `example-workflows.mdx`, Improve a product description, lines 74-84 and FLAG | Supported: `GF-Basket` is a parent (`sample-data.md` line 93); glossary → Product Family, inheritance from parent to variants | Applied |
| F3a | MCP-018: revoking from the PIM is a future improvement; "document how to remove the connector from Claude" | Scope | `quickstart.mdx`, Claude tab, line 70 and FLAG | Supported: Claude help article, "Remove custom connectors" | Applied |
| F3b | MCP-018: the same "from ... chatgpt" | Scope | `quickstart.mdx`, ChatGPT tab | Unverifiable: no OpenAI source we can read documents removal | Flagged, FB-064 |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1 | "If your application has no per-tool controls, any tool can run when your assistant calls it." replaced with a paragraph: "Your AI application controls whether it asks you to approve a tool call. Plytix controls what the connection is authorized to do: the actions your assistant can perform depend on the access granted when you connect to Plytix. If your AI application supports per-tool approvals, you can manage those separately in the application." FLAG: MCP-028 and FB-055 lines removed; consent-screen question kept with David's note. | David, Slack 9 Nov ("AI app" → "AI application" per the page's wording) |
| F2 | Intro: "Get a suggested rewrite for a standalone product, one with no parent or variants, and approve it before anything changes." Prompt and follow-up SKU `GF-Basket` → `GF-Chocolates`. Scope paragraph: "Saving the text updates the description value for that SKU through the tool that updates products. It doesn't change the description attribute itself. In Plytix, variants can inherit their parent's description, depending on the product family's settings, so check those settings before you update a parent product or a variant." FLAG: MCP-034 Core question replaced with a test note (use a product with `product_level` `0`). | David, Slack 9 Nov; `.claude/skills/writer/references/sample-data.md` lines 93-96; glossary → Variant (`product_level` `0` standalone) |
| F3a | Claude tab removal paragraph gains: "On a Team or Enterprise plan, owners remove the organization's connector in **Organization settings** > **Connectors**." The FB-055 FLAG under the tabs is replaced by a FLAG for the missing ChatGPT removal step (FB-064). | support.claude.com article 11175166 → "Team and Enterprise Owners can do this on their organization's behalf in Organization settings > Connectors" |

Checks: no em dashes, lowercase version names, or banned words in the 12 added lines. Build not rerun (MDX prose and comment edits only).

#### Not changed

- **F3b:** ChatGPT removal steps aren't documented by OpenAI's guides we could read; flagged as FB-064 for a test against production.
- **`tools.mdx` line 51** ("remove the Plytix connection in your AI application's settings"): already aligned with MCP-018.
- **"Plytix can't revoke connections":** not added; David describes it as a future improvement, and the pages don't document roadmap items.
- **"Draft content for a sales channel"** keeps `GF-Basket`: it only reads data, so inheritance doesn't matter there.

#### Flags

Added: FB-064 · Resolved: FB-055 · Updated: FB-054, FB-058 (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- `quickstart.mdx`, ChatGPT tab: add removal steps after testing against `https://pim.plytix.com/mcp` (FB-064).

#### Reply to David

```text
Thanks, David. I've applied all three:

1. MCP-028: Capabilities and permissions now says your AI application controls whether it asks you to approve a tool call, Plytix controls what the connection is authorized to do, and the actions depend on the access granted when you connect. Per-tool approvals are managed in the application. We'll keep the OAuth permissions and user roles question open until you've verified them.
2. MCP-034: the "Improve a product description" example now uses a standalone product (GF-Chocolates, since GF-Basket has variants). It says saving updates the description value for that SKU, and that variants can inherit the parent's description depending on the product family's settings.
3. MCP-018: the Claude tab keeps the removal steps and now also covers Team and Enterprise owners, who remove the organization's connector in Organization settings > Connectors. For ChatGPT, OpenAI's docs don't describe removing a custom MCP plugin, so we'll test it against pim.plytix.com/mcp and add the exact steps.

Open question
- If your team has already removed the Plytix plugin in ChatGPT, could you share the menu path and button labels?
```

### Run 2026-11-06 (2)

**Feedback from:** David, Slack, 6 Nov 2026 11:07, answering our three open questions from the previous run (FB-061, FB-062, and the Core questions behind FB-055 and FB-058). The changes are site-wide, not limited to the MCP pages.
**Approved by the user:** all. Launch scope set by the user before the proposal: the MCP pages plus the V1/V2 reference (not MCP pages only).

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1 | "Yes, v3 should be hidden for a later phase. We will just ship the mcp docs." | Scope | Site-wide: V3 reference, all nine API guides (all V3-based), Migrating to V3; V3 links on seven V1/V2 pages and in site code | Supported (Plytix release decision; the homepage was already V3-free, `app/(home)/page.tsx` line 4) | Applied, FB-061 resolved, FB-063 raised |
| F2 | "Yes, docs mcp should be turned off." | Scope | `fumadocs/app/api/mcp/route.ts` | Supported | Applied, FB-062 resolved |
| F3 | "I will get back to you soon with this info." | Question | MCP-018, MCP-028, MCP-034 | Not applicable (no answer yet) | No change; FB-055 and FB-058 noted |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1 | New `fumadocs/hidden-content.json` lists `reference/v3`, `guides/migrating-to-v3`, and the nine API guides. `lib/shared.ts` exposes it (`hiddenContent`, `isHiddenContent`, `v3Published`), and `lib/source.ts` drops those files from the source, so they leave the pages, sidebar, search, `llms.txt`, `.md` routes, and OG images. Files stay in place, so `api:build` still generates the V3 reference. | David, Slack 11:07 |
| F1 | `content/docs/guides/meta.json`: only "AI assistants > mcp" remains. | Same |
| F1 | `app/(docs)/layout.tsx`: the API Reference tab opens `/reference/v1-v2/api-v1-v2-reference` while V3 is hidden. `app/not-found.tsx`: buttons now "Plytix MCP" (`/mcp/overview`) and "API reference" (V1/V2 overview). `components/docs-page-view.tsx`: the "For V3 (Beta), see…" note on generated V1/V2 endpoint pages is off while V3 is hidden. | Same |
| F1 | `redirects.json`: `/guides` now goes to `/mcp/overview` (temporary, 307). `next.config.mjs` skips redirects whose destination is hidden, so about 200 old `/docs/reference/v3/...` URLs 404 instead of redirecting to a hidden page (105 redirects remain, none to V3). | Same |
| F1 | `reference/index.mdx`: V3 card and Migration overview sentence removed; one V1/V2 card; new description. | Same |
| F1 | `reference/v1-v2/api-v1-v2-reference.mdx`: V3 callout and "New integrations should use V3…" removed; "the same bearer-token authentication as V3" → "bearer-token authentication"; "and several differ from V3" dropped; description now "Reference for the V1 API and the V2 (beta) endpoints, covering the core concepts, authentication, and every resource you can work with." | Same |
| F1 | `errors-status-codes.mdx`: callout and "How this differs from V3" section removed; cards now Authentication and Rate limits; description drops the V3 comparison. | Same |
| F1 | `filtering-and-search.mdx`: callout and "V3 has no equivalent of these endpoints." removed; cards now Pagination and Get available product filters. | Same |
| F1 | `pagination.mdx`: callout and "How this differs from V3" section removed; cards now Filtering and search and Search products. | Same |
| F1 | `rate-limits.mdx`: callout removed; the V3 pointer for plan values replaced with a table (Free: 20 requests per 10 seconds, 2,000 per hour; PRO and Standard+: 50 and 5,000); the hidden FLAG now keeps only the V1/V2 and V3 shared-count question; V3 card → Errors and status codes. | `materials/api-references/v1-reference/Plytix API v1_v2 Rate Limits.pdf`, p. 1 → "Free 20 requests per 10 seconds 2,000 requests per hour / PRO and Standard+ 50 requests per 10 seconds 5,000 requests per hour" |
| F1 | `token-authentication.mdx`: callout and the V3 sentence removed; cards now Get an access token and Rate limits. | David, Slack 11:07 |
| F2 | `app/api/mcp/route.ts` and `lib/mcp-search.ts` (used only by the route) removed; `/api/mcp` returns 404. | Same |

Checks: `npm run types:check` and `npm run build` pass. The build prerenders 308 routes: 0 under `/reference/v3`, 0 under `/guides`, 6 under `/mcp`, the V1/V2 reference, and no `/api/mcp`. The only visible "V3" text left is MCP-015's approved Quickstart sentence. No em dashes or lowercase version names in the added lines; descriptions are 123-135 characters.

#### Not changed

- **F3:** no answer yet; FB-055 and FB-058 stay open.
- **"V1/V2 (Legacy)" label:** kept per `guideline.md` line 22 (Plytix item 19); raised as FB-063.
- **Quickstart sentence "You don't need V3 API beta access or a V3 access token…":** kept; it's David's approved MCP-015 wording and has no link.
- **Hidden `{/* FLAG */}` comments mentioning V3:** kept; they don't render and are stripped from `llms.txt`.

#### Flags

Added: FB-063 · Resolved: FB-061, FB-062 · Updated: FB-055, FB-058 (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- When V3 is published: empty `hidden-content.json`, restore `guides/meta.json`, revert the V1/V2 page edits from this change, and point `/guides` back to `/guides/what-is-the-plytix-api`.
- `.claude/skills/writer/references/information-architecture.md`: record the November 9 launch scope.
- `reference/v1-v2/rate-limits.mdx`: the V1/V2 rate-limits brief also documents the `429` body, `Retry-After` and `RateLimit-*` headers, and the `rate_limit` token claim, which the page doesn't cover yet.

#### Reply to David

```text
Thanks, David. Here's what I've changed for the November 9 launch:

1. V3 is hidden. The V3 API reference, the API guides (they're all written for V3), and the Migrating to V3 section are off the site, so at launch it's the homepage, the six MCP pages, and the V1/V2 reference. The V1/V2 pages no longer link to V3, and the V1/V2 rate limits page now lists the plan limits itself. The V3 content is kept ready for the later phase.
2. The docs MCP is turned off. /api/mcp on the docs site now returns a 404.
3. Thanks, we'll keep the Core questions open until you hear back.

Open questions
- We've kept the V1/V2 API reference public at launch, since the homepage points to it. If "just the MCP docs" meant the MCP pages only, let me know and I'll hide the V1/V2 reference too.
- With V3 hidden, the reference is still labelled "V1/V2 (Legacy)", per your design feedback (item 19). Should we keep "Legacy" at launch, or drop it until V3 is out?
```

### Run 2026-11-06

**Feedback from:** David, Slack message to Marcos on URL structure (drop `/docs`, use `/mcp/overview`, `/mcp/quickstart`, `/mcp/tools`, no Documentation MCP), plus the copy and content findings sheet MCP-001 to MCP-042, saved as `materials/api-references/mcp/Plytix MCP - Copy and Content Findings - Platform MCP.csv`. Also used: OpenAI's "Add custom MCP server" guide (checked 2026-11-06, for MCP-019).
**Approved by the user:** all proposed items through plan approval, with these decisions: keep the MCP pages in the Guides sidebar (no new tab), drop `/docs` for all guides too, unpublish the Documentation MCP page to `internal-drafts/`, and hold MCP-028 for Core.

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| S1 | `/docs` prefix is redundant on `docs.plytix.com` | Structure / flow | Site routes | Preference (no conflicting source) | Applied site-wide (user's decision) |
| S2 | MCP at `/mcp/overview`, `/mcp/quickstart`, `/mcp/tools` | Structure / flow | MCP section | Preference | Applied; the other three pages at `/mcp/example-workflows`, `/mcp/troubleshooting`, `/mcp/changelog` |
| S3 | No Documentation MCP | Scope | `guides/documentation-mcp.mdx`, Overview | Supported (David is the decision owner) | Applied: page unpublished; `/api/mcp` server flagged (FB-062) |
| MCP-001 | Remove Beta from the hero button | Tone / wording | Homepage hero | Preference | Applied |
| MCP-002 to 010, 012 | Overview copy, cards, related links | Tone / wording, Scope | Overview | Preference; MCP-007 Unverifiable scope note (FB-058) | Applied |
| MCP-011 | Next-page link points back to Overview | Structure / flow | Overview navigation | Supported (link item in `meta.json`) | Fixed by the restructure |
| MCP-013 to 018 | Quickstart copy, Claude org setup split, removal | Tone / wording, Structure | Quickstart | Preference; UI labels untested | Applied |
| MCP-019 | Remembered approvals scope | Factual | Quickstart, ChatGPT tab | Supported: OpenAI guide → "You can choose to remember the approve or deny choice for a given tool for a conversation" | Applied, with the confirmed scope |
| MCP-020, 021 | Verification steps, `YOUR-SKU` | Factual, Tone | Quickstart, Verify the connection | Supported (editorial) | Applied |
| MCP-022 to 027 | Capabilities copy, heading, column | Tone / wording | Capabilities and permissions | Preference | Applied |
| MCP-028 | "restrictions enforced by Plytix" | Factual | Capabilities, Permissions | Unverifiable (David's note: Core confirmation required) | Held, FB-058 |
| MCP-029 to 034 | Example workflow copy and prompts | Tone / wording, Factual | Example workflows | Preference; MCP-034 Unverifiable inheritance (FB-058) | Applied |
| MCP-035 to 040 | Troubleshooting copy and heading | Tone / wording | Troubleshooting | Preference | Applied |
| MCP-041 | Changelog date November 9 | Factual | Changelog | Inconsistent with David's 29 Oct date; newer statement wins | Applied |
| MCP-042 | "Usage notes" scope line | Tone / wording | Changelog | Preference | Applied |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| S1, S2 | `fumadocs/lib/shared.ts` gets a `sections` table (`guides/mcp` → `/mcp`, `reference` → `/reference`, `guides` → `/guides`). Routes `app/(docs)/guides/` and `app/(docs)/mcp/` replace `app/(docs)/docs/`. `proxy.ts` serves `.md` for every section. `redirects.json` adds permanent redirects for the MCP pages, `/docs/guides/:path*`, `/docs`, `/mcp`, and `/guides`. All internal links in content, overlays, components, and the homepage were updated, and the link check in `scripts/api/lib/validate.mjs` now resolves `/guides` and `/mcp`. `npm run api:build` was rerun. The Overview keeps the page title "Plytix MCP" and shows as "Overview" in the sidebar through a new `sidebarTitle` frontmatter field (`lib/sidebar-title-plugin.ts`). `content/docs/index.mdx` (Documentation home) moved to `internal-drafts/documentation-home.mdx`. | David's Slack message |
| S3 | `guides/documentation-mcp.mdx` moved to `internal-drafts/guides/`, removed from `guides/meta.json` | David's Slack message |
| MCP-001 | Beta badge removed from the hero button; the MCP card keeps it | Sheet |
| MCP-002 | Callout: "To enable the Plytix MCP beta for your account, contact your account manager. Explore the available tools in Capabilities and permissions, and check the changelog for updates." | Sheet |
| MCP-003 | Intro: "This page introduces the Plytix MCP and explains how access works. Use the guides below to connect your AI assistant, explore the available capabilities, try example workflows, and troubleshoot common issues." | Sheet |
| MCP-004 | "After you connect, your AI application discovers the available Plytix tools. Ask your assistant a question or describe a task in natural language. When needed, specify that it should use the Plytix connection." | Sheet |
| MCP-005 | "The Plytix MCP provides tools for working with your catalog through an AI assistant. See Capabilities and permissions for the available operations. Tools may be added, updated, or removed over time, with changes recorded in the changelog." (V3 API link removed) | Sheet |
| MCP-006 | Documentation MCP paragraph removed | Sheet |
| MCP-007 | "You sign in to Plytix with OAuth to authorize your AI application. The available tools and the access granted to the connection determine what your assistant can do." | Sheet |
| MCP-008 | Get started intro as proposed | Sheet |
| MCP-009, MCP-010 | Shared card descriptions applied on the Overview, Quickstart, Example workflows, and Troubleshooting | Sheet |
| MCP-011 | `meta.json` lists `overview` as a page instead of a link item, so its next page is Connect your AI assistant | Sheet; verified in the built site |
| MCP-012 | Related articles: Capabilities and permissions, Example workflows, Troubleshooting (Documentation MCP and Authentication cards removed) | Sheet |
| MCP-013, 014, 016 | Quickstart intro, prerequisites, and tab lead-in as proposed | Sheet |
| MCP-015 | "You don't need V3 API beta access or a V3 access token to use the Plytix MCP. Sign in to Plytix with OAuth when your AI application prompts you." (no link; "V3 API" per `guideline.md`) | Sheet; `guideline.md` |
| MCP-017 | Claude Team/Enterprise text split into **Organization setup** (role details plus five numbered steps) and **Member sign-in** (three numbered steps) | Sheet; existing steps from Claude's guide |
| MCP-018 | "To remove the connection, open Customize > Connectors and find Plytix. Select Remove, or open its three-dot menu and select the removal option. Complete any confirmation prompts." | Sheet |
| MCP-019 | "Review each tool request before approving it. Choose to remember an approval only if you trust the tool to make further changes without another review. A remembered approval applies to that tool for the rest of the conversation, and a new conversation asks for confirmation again." | OpenAI guide → "it will apply that choice for the rest of that conversation" and "New conversations will prompt for confirmation again." |
| MCP-020 | Verification is now (1) check the tool list, (2) run the product lookup; the "What can you do" prompt was removed; closing line "An answer that only describes the available capabilities doesn't confirm a successful connection, so always finish with the product lookup." | Sheet |
| MCP-021 | Replacement instruction above the prompt; prompt "Using Plytix, find the product with SKU YOUR-SKU and show its SKU, name, and description. Don't change anything." Same change on Example workflows → Find a product, which the Quickstart cites as the same prompt | Sheet |
| MCP-022 to 027 | Capabilities intro, tool-refresh paragraph, heading "Available capabilities" (anchor updated in links), column "Usage notes", permission bullet, client-controls paragraph as proposed; "in this release" also dropped from the channels sentence | Sheet |
| MCP-029 to 034 | Example workflows intro, supplier prompt and coverage note, categories prompt with `YOUR-SKU`, approval workflow, description scope with the inheritance check | Sheet |
| MCP-035 to 040 | Troubleshooting intro, connection, refresh, tool-call, results heading "Fewer results are returned than expected", and pagination text as proposed | Sheet |
| MCP-041 | Changelog heading "November 9, 2026"; FLAGs on the Overview, Quickstart, Capabilities, and Changelog updated | Sheet |
| MCP-042 | "Usage notes: The initial beta supports product data, assets, and the catalog structures described in Capabilities and permissions. Channel management is outside the supported scope." | Sheet |

House style applied to David's wording: contractions ("don't", "doesn't", "couldn't"), straight apostrophes, bold UI labels, "V3 API" naming. Checks: no em dashes, banned words, `v1/v2/v3`, H4 headings, or curly quotes on the six pages; descriptions 126 to 145 characters. `npm run api:build`, `api:test` (11/11), `types:check`, and `next build` pass. On `next start`, all six `/mcp/*` pages, `/guides/quickstart`, and `/reference/v3` return 200, old URLs return 308 to the right targets, `/guides/documentation-mcp` and `/guides/mcp/overview` return 404, and the `.md` versions return Markdown. `npm run lint` fails before linting (`typescript-eslint` doesn't support the installed TypeScript 7); that's unrelated to this change.

#### Not changed

- **MCP-028:** held. The current sentence stays until Core confirms which restrictions Plytix enforces (FB-058; David's own note on the item).

#### Flags

Added: FB-060, FB-061, FB-062 · Updated: FB-055, FB-056, FB-057, FB-058 · Resolved: FB-040 (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- Before November 9: test the Quickstart tabs (including the Claude organization setup and removal labels) and every example workflow against `https://pim.plytix.com/mcp`.
- `.claude/skills/writer/references/`: `information-architecture.md`, `glossary.md`, `projectConvention.md`, `style-guide.md`, and `overlay-authoring.md` updated for the new routes and the unpublished Documentation MCP.
- FB-061: if Plytix hides the V3 reference and guides at launch, the Guides and API Reference tabs need a separate change.

#### Reply to David

```text
Thanks, David. The structure works with the portal. I've applied it, along with the copy findings, and it'll be on staging after the next deploy:

URL structure
- The /docs prefix is gone everywhere, not just for MCP. Guides are now under /guides/..., and every old /docs URL redirects to its new address.
- The MCP pages are /mcp/overview, /mcp/quickstart (Connect your AI assistant) and /mcp/tools (Capabilities and permissions). Example workflows, Troubleshooting and Changelog sit next to them at /mcp/example-workflows, /mcp/troubleshooting and /mcp/changelog. They stay under AI assistants in the Guides sidebar.
- The Documentation MCP page is unpublished, and the MCP pages no longer mention it.

Copy findings (MCP-001 to MCP-042)
- Applied all of them except MCP-028, with small house-style tweaks (contractions, "V3 API" naming).
- MCP-001: the hero button no longer has the Beta badge; the MCP card and the docs keep it.
- MCP-011: the Overview's next page is now Connect your AI assistant.
- MCP-019: OpenAI's guide confirms a remembered approval applies to that tool for the rest of the conversation, and a new conversation asks again, so the page says exactly that.
- MCP-021 and MCP-032: the prompts use YOUR-SKU with the replacement instruction right above them. "Find a product" uses the same prompt, since the Quickstart points to it.
- MCP-041: the changelog entry is now dated November 9, 2026.
- MCP-028: held until Core confirms which restrictions Plytix enforces, so the current sentence stays.

Open questions
- Do any links outside the docs (help center, emails, product UI) point to /docs/... URLs you'd like updated rather than redirected?
- MCP-005 and MCP-015 say the V3 API is a separate publication. Should the V3 reference and V3 guides be hidden at the November 9 launch, or does the portal launch with them?
- The Documentation MCP server (/api/mcp on the docs site) is still running, just unannounced. Should we turn it off for launch?
- For Core: which restrictions Plytix enforces on an authorized connection (MCP-028), how a description update through the MCP affects parent and variant inheritance (MCP-034), and whether a connection can be revoked from inside Plytix (MCP-018).
```

### Run 2026-11-04

**Feedback from:** David, written review of the staging site (MCP section and homepage). Also used: `materials/api-references/mcp/Plytix MCP Documentation Brief.pdf` (27 Oct 2026), and Claude's and OpenAI's connector guides (checked 2026-11-04).
**Approved by the user:** all, through plan approval (staging only; one Connect page with Claude and ChatGPT tabs; no screenshots for now)

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1 | "add separate, step-by-step instructions for Claude and ChatGPT ... Screenshots would help." | Scope | Connect your account | Supported (official client guides); the brief wanted tabs only after testing, and David's newer request wins | Applied as tabs, with a FLAG that they're untested; screenshots deferred |
| F2 | "keep the current URL as the overview and organize the content into: Overview, Connect ..., Capabilities and permissions, Example workflows, Troubleshooting, Changelog" | Structure | Whole page, `meta.json` | Supported (supersedes the brief's one-page layout) | Applied |
| F3 | "The capabilities section should remain a summary." | Scope | Available capabilities | Already aligned (brief [8]) | Kept as a summary |
| F4 | Homepage: "Broadening the headline to 'Build with Plytix' and mentioning both the API and MCP." | Scope | `app/(home)/page.tsx` hero | Preference | Applied |
| F5 | "Adding an 'Explore Plytix MCP' button with a Beta label in the main section." | Scope | Hero | Preference | Applied |
| F6 | "Adding a dedicated MCP card ... The Help Center can remain accessible through the footer." | Scope | Homepage cards | Supported (`components/site-footer.tsx` links the Help Center) | Applied; Help Center card removed |
| F7 | "the public homepage should direct users to the available reference and avoid instructions that depend on API v3." | Scope | Hero button, Get started and API reference cards | Supported | Applied; all point to the V1/V2 reference |
| F8 | "Permissions: qualify the statements that users can configure access per tool ... flag any Plytix-side permission details" | Factual | Intro, step 5, capabilities intro, troubleshooting accordion | Supported (brief p. 3; client guides) | Applied; FB-058 added, FB-054 and FB-055 updated |
| F9 | "replace 'always current' with wording explaining that applications may need to refresh their tool list" | Factual | Available capabilities | Supported (OpenAI guide: refresh on the plugin's details page) | Applied, plus a new troubleshooting accordion |
| F10 | "saving a description updates an attribute value on a product, rather than the product attribute definition" | Factual | Improve a product description | Supported | Applied |
| F11 | "the Troubleshooting link points to #troubleshooting" | Factual | Verify the connection, step 3 | Supported | Applied (links to the Troubleshooting page) |
| F12 | "simplify the layout and show the verification date once above the table" | Structure | Capabilities table | Supported | Applied |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1 | `connect.mdx`: `Tabs` for Claude (plans, Team and Enterprise owner setup, **Customize** > **Connectors** > **+ Add** > **Add custom connector**, OAuth sign-in, **+** > **Connectors** toggle, approvals, disconnect) and ChatGPT (chatgpt.com/plugins > **Add custom MCP server**, **OAuth**, **Create as a plugin**, install, sign in, `@` mention, write confirmations, refresh). Shared prerequisites, connection details, and "Verify the connection" | support.claude.com article 11175166; developers.openai.com custom-mcp-server guide |
| F2 | Six pages; `meta.json` lists `[Overview](/docs/guides/platform-mcp)` and the five child pages | David's review |
| F4-F7 | Hero "Build with Plytix", copy on the API and the MCP, **Get started** to the V1/V2 reference, **Explore Plytix MCP** with a Beta pill; cards Get started (V1/V2 token authentication), API reference (V1/V2), Plytix MCP (Beta) | David's review |
| F8 | "What your assistant can do depends on the tools in the current release and the access you grant when you authorize the connection." New Permissions section: release tools, OAuth access, and application controls that "differ between applications, and some applications offer none" | Brief p. 3 |
| F9 | "Some AI applications keep the list they got when you connected, so after a release you may need to refresh the connection, or remove it and connect again" | OpenAI guide |
| F10 | "Saving the text updates the value of the description attribute on that one product. It doesn't change the description attribute itself" | David's review |
| F11 | Link now `/docs/guides/platform-mcp/troubleshooting` | Built HTML check |
| F12 | Columns: Capability, What you can do, Limitations; "**Last verified:** October 29, 2026" above the table; the Access column dropped, with one sentence saying every capability has read and write tools | Tool inventory CSV |

#### Not changed

- **F1, screenshots:** deferred until the server is live on November 6 and both flows are tested.

#### Flags

Added: FB-058 · Updated: FB-054, FB-055 (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- `fumadocs/content/docs/index.mdx` ("Documentation home") and `fumadocs/app/not-found.tsx` still link V3 first; align them with F7 before the site goes public.
- November 6: test both tabs and every example prompt against `https://pim.plytix.com/mcp`, and add screenshots.

#### Reply to David

```text
Thanks, David. I've applied your feedback on staging:

1. Connection steps: the new "Connect your AI assistant" page has separate Claude and ChatGPT tabs. Each covers prerequisites, where to add the connection, the server URL, OAuth sign-in, turning the connection on, and tool approvals. A shared "Verify the connection" section ends with a first query. The official Claude and OpenAI guides stay as extra references. Screenshots aren't in yet: we'll test both flows against pim.plytix.com/mcp once it's live on November 6 and add them then.
2. Sidebar: Plytix MCP now has Overview (same URL), Connect your AI assistant, Capabilities and permissions, Example workflows, Troubleshooting, and Changelog. Capabilities stays a summary.
3. Homepage: the headline is now "Build with Plytix" and covers both the API and the MCP. There's an "Explore Plytix MCP" button with a Beta label, and a Plytix MCP card next to Get started and API reference. The Help Center card is gone, and the footer still links it. The main button and the Get started and API reference cards point to the V1 and V2 reference, with no V3 steps.
4. Content fixes:
- Permissions: per-tool controls are now described as features of the AI application, where it offers them, with Claude and ChatGPT examples.
- Tool updates: "always current" is gone. The page explains that some applications keep the tool list from when you connected, so you may need to refresh or reconnect after a release.
- Description example: it now says saving updates the description value on that product, not the description attribute itself.
- Broken anchor: the link now goes to the new Troubleshooting page.
- Capabilities table: three columns (Capability, What you can do, Limitations), with the verification date shown once above the table.

Open questions for Core:
- Which Plytix role does someone need to connect? Can the assistant see and change only what that user can in Plytix (for example, can a user without edit rights run write tools)?
- Can a user or admin see and revoke MCP connections from inside Plytix?
- Does the Plytix OAuth consent screen let users narrow access, for example to read-only, or does it always grant every tool?
- Is the tool inventory sheet the final tool list for the November 6 release?
```

### Run 2026-10-29

**Feedback from:** David, written answers to our MCP page questions, plus the tool inventory sheet (saved as `materials/api-references/mcp/Plytix MCP - Tool Inventory - Tools.csv`)
**Approved by the user:** all ("Proceed with the changes")

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1 | "The production server url will be: pim.plytix.com/mcp" | Factual | Connection details table, step 2, "The connection fails" accordion, top FLAG | Accepted on David's authority (not live until November 6) | Applied |
| F2 | "The MCP access is independent to API v3." | Factual | Prerequisites, after the connection details | Supported | Applied |
| F3 | "MCP is under beta access ... contact your account manager." | Scope | Beta callout, Prerequisites | Supported | Applied |
| F4 | "the MCP Oauth is independent to API v3 token management." | Factual | Prerequisites | Already aligned; FLAG narrowed | Applied |
| F5 | "set on the LLM side and user will be able to set different access to every available tool." | Factual | Intro, Add the Plytix MCP steps, "Your assistant says it can't do what you asked" accordion | Supported (DEV connector screenshot) | Applied |
| F6 | Tool inventory sheet; "the optimized title is shown in the frontend of your model as tool list." | Factual / Scope | Available capabilities | Supported (inventory CSV); titles not in the sheet | Applied |
| F7 | "release date is expected to be the next friday 6th of november" | Factual | Changelog | Supported | Applied |
| F8 | "Regarding the proposal of use cases, they are good." | Scope | Example workflows | Supported | Applied |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1 | `<plytix-mcp-url>` replaced with `https://pim.plytix.com/mcp` in three places; top FLAG narrowed to testing before publishing | David's answer; DEV URL `https://pim.dev.plytix.com/mcp` in the 27 Oct brief for the scheme |
| F2, F4 | "The Plytix MCP is separate from the V3 API, so you don't need V3 or a V3 access token to connect. The OAuth sign-in authorizes your AI application, separately from the access tokens in the **API v3** tab." FLAG narrowed to revocation from Plytix | David's answer; glossary → Plytix MCP ("Authenticates with OAuth") |
| F3 | Callout: "To turn it on for your account, contact your account manager." Prerequisite: "Plytix MCP access turned on for your Plytix account. To request it, contact your account manager." FLAG narrowed to the signing-in role | David's answer |
| F5 | Intro now says access is set per tool in the AI application; new step 5 "**Set** the access for each Plytix tool..."; step 4 is now "**Complete** the authorization when Plytix asks you to."; added "To disconnect, remove the Plytix connection in your AI application's settings."; accordion points to per-tool settings | David's answer; Claude connector screenshot for "Plytix PIM - DEV" (per-tool allow, approval, block; **Disconnect**) |
| F6 | Capability table filled with eight rows (products, product categories, product lists, attributes and attribute groups, families, relationships, assets, asset categories and asset lists), all read and write, last verified October 29, 2026; intro notes tools appear by short title and that read and write tools can get different access; FLAG rewritten to the DEV vs inventory discrepancy | `materials/api-references/mcp/Plytix MCP - Tool Inventory - Tools.csv` (72 tools: 12 search, 11 get, 11 create, 12 update, 11 delete, 6 link, 6 unlink, 3 unset) |
| F7 | Changelog entry "November 6, 2026": beta release, Added (links to Available capabilities), Limitations (product and asset data only; channels not available) | David's answer; inventory "all in PIM" |
| F8 | Three workflows added: "Draft content for a sales channel", "Check a supplier file before you import it", "Answer product questions for your team" | David's answer; glossary → Channel; `sample-data.md` (`GF-Basket`) |

Also resolved in the page: the content-review FLAG ("[a supported selection]"). The search tools take V3 filter syntax, and V3 filters products by category name (`categories.name=Drinkware`, `filter-operators.mdx` line 96), so "in the Drinkware category" stays.

#### Not changed

- None. The tool-title column wasn't added because the inventory has no titles (FB-056).

#### Flags

Added: FB-054, FB-055, FB-056, FB-057 · Resolved: none (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- `.claude/skills/writer/references/information-architecture.md` line 47: update the "blocked on flags" list.
- `.claude/skills/writer/references/glossary.md`, Plytix MCP entry: add the account-manager activation and the separation from V3.

#### Reply to David

```text
Thanks, David. I've updated the Plytix MCP page:

- Server URL: the page now uses https://pim.plytix.com/mcp throughout.
- Beta access: the beta callout and the prerequisites say access is turned on per account, and to contact the account manager to request it.
- V3: the page says the Plytix MCP is separate from V3, so readers don't need V3 or a V3 access token, and the OAuth sign-in is separate from the tokens in the API v3 tab.
- Tool access: a new step tells readers to set access for each tool in their AI application (let it run, require approval, or block it), and to disconnect there too. Troubleshooting now points to those settings.
- Tool list: Available capabilities now summarizes your sheet in eight groups, from products to asset categories and lists, with the access and limits for each, such as deletes that can't be undone.
- Release date: the changelog starts with a November 6, 2026 beta entry.
- Use cases: I've added all three as example workflows: drafting channel content from product data, checking a supplier file against the catalog, and answering product questions for internal teams.

Open questions:
- Can you confirm the full URL is https://pim.plytix.com/mcp? We'll test the page against it on November 6.
- Which Plytix role does the person signing in need, and does the assistant see only what that user can see?
- Can a user or admin see or revoke MCP connections from inside Plytix?
- Is your sheet the tool list for the release? Our Claude connection to the DEV server shows 25 read-only tools, including "Get product categorization", which isn't in the sheet. The sheet also doesn't have the display titles. Could you share them?
```

---

## Update and delete records

**Page:** `fumadocs/content/docs/reference/v3/updates-and-deletes.mdx` · **Page type:** Reference

### Run 2026-12-07

Part of a multi-page run (F1, F2); see [API V3 beta: answers to the December questions](#api-v3-beta-answers-to-the-december-questions-multi-page).

### Run 2026-12-04

**Feedback from:** David, December update (three messages, numbered D1-D19 in `materials/project-references/brief/2026-12-04-david-december-update.md`), with the Dev appendix of 2026-12-03. Page 1 of the December page-by-page pass.
**Approved by the user:** all (F1-F5)

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1 | D2: PATCH returns `200` with the updated resource in `data`, also on field paths | Factual | Key points, line 12; What a write returns, lines 51, 56; What a PATCH replaces, line 84; Write safely, line 130 | Supported | Applied |
| F2 | D3 (and the D1 baseline): family routes use `product_attribute_definition_id`; the link routes changed | Factual | Choose a method, lines 31-37; What a write returns, line 55; Change a single field, line 120 | Supported, with a flag | Applied |
| F3 | D6: deleting a variant's field path restores the inherited value | Factual | Key points, line 16; What DELETE removes, callout lines 103-105 | Supported by the newer Dev result; conflicts with our 2026-10-15 test (flag) | Applied |
| F4 | D2 (appendix): `PATCH /products/{id}/label` returns `200` | Factual | Choose a method, line 26; What DELETE removes, line 107 | Supported, with a flag | Applied |
| F5 | D8-D11: V3 now has bulk writes (`202`, then a job) | Scope | What a write returns, table lines 53-57; hidden note line 122; Write safely, line 131 | Supported | Applied |
| F6 | D7: don't carry over quotas, or assume each request counts as one | Factual | Write safely, line 131 | Already aligned | Not changed |
| F7 | D4, D5: removed fields, relationship directions | Factual | Not on this page | Not applicable | Not changed |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1 | Key point: "PATCH returns `200` with the updated record in `data`, and DELETE returns `204` with no body." What a write returns: "A PATCH returns the whole updated record in `data`, even when you change one field. A DELETE returns no body." Update row: "`200` \| The updated record in `data`. A PATCH on a field path returns the whole record, not only that field". After the field-path example: "This returns `200` with the updated product in `data`, and leaves every other attribute intact." Write safely: "Don't parse a write response for values" became "**Check what a write returns.** A PATCH returns the updated record in `data`, so you can confirm the change without reading the record again. A read right after you link or unlink a family attribute may not show the change yet, so check again later instead of repeating the write." | `fumadocs/upstream/CHANGES.md` (all 26 PATCH operations return `200` with `Update<Entity>Response`); appendix → "Update a product": "`data` contains the product, not just the label" |
| F2 | The three-row link table (`/categories`, `/groups`, `/attributes`) became an intro sentence ("Links between records have their own routes, under `/-/link/` on one of the two records…") and a Link \| Route \| PATCH changes table with the product-to-category, attribute-to-group, and attribute-to-family `/-/link/` routes, linked to their reference pages. Create row: dropped "Linking a category to a product returns only the linked category's `id`". Change a single field: "Link routes, under `/-/link/`, are the only deeper paths. Other nested paths aren't part of V3." | `fumadocs/upstream/CHANGES.md` → "Link routes are restructured"; appendix: "use the new `product_attribute_definition_id` path segment" |
| F3 | Key point: "On a variant, erasing a value it overrode brings back the value it inherits from its parent." The warn callout "Erasing a variant's value doesn't restore inheritance" became `info`, "Deleting a variant's value restores the inherited one": "On a variant, DELETE on `attributes/<label>` removes the value the variant set, and the variant shows its parent's value again. The variant's `attribute_sources.inherited` lists `attributes.<label>` again. Check on a test record before running a delete across a catalog." | Appendix → "Read and restore an inherited value": "`"Text parent"`; `data.attribute_sources.inherited` contains `attributes.test_text` again" |
| F4 | Change one field row: "On a product, `<field>` is a top-level field such as `label`, or a custom attribute, `attributes/<label>`". What DELETE removes: "On a product, PATCH on a field path works for a custom attribute, `attributes/<label>`, and for a top-level field such as `label`. DELETE on a field path removes a custom attribute's value." | Appendix → "Update a product": "`PATCH /api/v3/products/{id}/label` … `200 OK`" |
| F5 | New row: "Bulk create, update, or delete \| `202` \| `data.bulk_job_id`. The batch was accepted, not finished: check the job with [Get a bulk job](/reference/v3/bulk/get-bulk-job)". Write safely: "Pace a long run of writes. V3 has no bulk write endpoints…" became "**Send large product changes as a bulk request.** To create, update, or delete many products, send one batch and check the job's results. See [Update products in bulk and check the results](/guides/updating-products-in-bulk). For other resources, a large change is many single requests, so pace them. See [Rate limits](/reference/v3/rate-limits)." Hidden note: the "Async operations" part now says bulk product writes are public since the December 3 spec and its supplements, and the page points to the bulk guide. | `fumadocs/upstream/supplements/product-bulks.json` (`202`, `BulkJobAcceptedResponse`); `bulk-jobs.json`; appendix: "`202 Accepted` means the request was accepted for processing, not that the products were updated" |

#### Not changed

- **F6:** already aligned. The page states no quota and doesn't count requests; it only links to Rate limits.
- **F7:** not applicable. Removed fields belong on the migration pages and the asset and category reference (done in the overlays); relationship directions belong on the data model page.

#### Flags

Added: FB-075, FB-076, FB-077 (details in [`feedback-flags.md`](feedback-flags.md))

#### Follow-ups on other pages

- `fumadocs/overlays/ops/products.yaml`, Update a product field: still says the field route changes one custom attribute. Add top-level fields such as `label` (F4, FB-076).
- `.claude/skills/writer/references/glossary.md`: the Product Family notes cite `POST /api/v3/product-families/{id}/attributes`, and the Variant notes cite `overwritten_attributes`. Update both to the December 3 spec.

#### Reply to David

```text
Thanks, David. I've updated Update and delete records in the V3 reference (still staged):

- D2: PATCH now returns 200 with the updated record in data, on the record and on a field path. DELETE stays 204 with no body. The page no longer tells readers to read the record back after an update.
- D2: a product's field path now covers top-level fields such as label, following the appendix's PATCH /products/{id}/label example.
- D3: the link routes are the new /-/link/ routes, with product_attribute_definition_id for families. The December 3 spec also moved the product-to-category and attribute-to-group links to /-/link/ routes, with a PATCH for order, so the page lists all three. It also warns that a read right after linking or unlinking a family attribute may not show the change yet.
- D6: deleting a value a variant overrode now brings back the parent's value, and attribute_sources.inherited lists it again.
- D8-D11: bulk create, update, and delete are in the table (202 with data.bulk_job_id), and the page points to the new bulk guide instead of saying V3 has no bulk endpoints.
- D7: no change needed here. The page states no quota and only links to Rate limits.
- D4 and D5 (removed fields, relationship directions) aren't on this page. I'll cover them on the migration and data model pages in the next passes.

Open questions
- In October, our own test found that deleting a variant's value left it empty, with no fallback to the parent. Is restoring the inherited value new since attribute_sources, and will it hold on the beta and in production?
- Which top-level product fields can be changed through the field path: label only, or also status, gtin, and thumbnail_id? Do GET and DELETE work on them too?
- The new link routes don't declare a response body. What does data hold after a link (201), and on a link read or update (200)?
```

---

## Responses and updates

**Page:** `fumadocs/content/docs/guides/migrating-to-v3/responses-and-updates.mdx` · **Page type:** Reference (migration guide)

Earlier run (2026-10-14, David's written review) predates this log; its results are in [`feedback-flags.md`](feedback-flags.md) → Responses and updates.

### Run 2026-12-07

Part of a multi-page run (F1); see [API V3 beta: answers to the December questions](#api-v3-beta-answers-to-the-december-questions-multi-page).

### Run 2026-12-04

**Feedback from:** David, December update (three messages, numbered D1-D19 in `materials/project-references/brief/2026-12-04-david-december-update.md`), with the Dev appendix of 2026-12-03. Page 2 of the December page-by-page pass.
**Approved by the user:** all (F1-F3)

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1 | D2: PATCH returns `200` with the updated resource in `data` | Factual | Frontmatter, line 3; Response conventions, line 20; Response shapes, lines 26, 66-70; Updates return no body, lines 83-87; How PATCH treats the attributes map, lines 121, 139, 164 | Supported | Applied |
| F2 | D3: link routes changed | Factual | Empty values, null, and deletion, line 211 | Supported | Applied |
| F3 | D6: deleting a variant's field path restores the inherited value | Factual | Empty values, null, and deletion, line 210; callout and flag, lines 213-218 | Supported by the newer Dev result; conflicts with our 2026-10-15 test (FB-075, FB-021) | Applied |
| F4 | D4: removed asset and category fields | Factual | Not on this page | Not applicable | Not changed |
| F5 | D5: relationship directions | Factual | Not on this page | Not applicable | Not changed |
| F6 | D7: quotas | Factual | Not on this page | Not applicable | Not changed |
| F7 | D8-D11: bulk | Scope | Not on this page | Not applicable | Not changed |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1 | Description: "Compare V1/V2 and V3 response conventions, and learn the update and delete behaviors that break migrated code, such as replacing the attributes map." Update (PATCH) row, V3: "`200` with `data` as an object holding the updated record, also for a PATCH on one field. For products, it has the same fields as a create". Response shapes: "the `204` from a DELETE has no body to parse" and "a single-record GET, a create, and an update return an object"; the `HTTP/1.1 204 No Content` example became a `200` JSON example with `"label": "Gift basket, deluxe"` in `data`. "Updates return no body" became "Updates return the updated record": "V3's PATCH returns `200` with the updated record in `data`, so you can check the result without reading the record again. A PATCH on one field, such as `attributes/brand`, returns the whole record too, not only that field." and "Code that reads V1/V2 update or create responses needs checking: `data` is now an object rather than an array. For products, an update and a create both leave out expanded relations such as `categories`, `assets`, and `thumbnail`, so read the record back if your integration needs them." The three attribute-map examples now say "The updated product shows…", and the single-attribute example "This returns `200` with the whole product in `data`, and leaves every other attribute untouched." | `fumadocs/upstream/openapi-v3.json` → `PATCH /api/v3/products/{identifier}` and `/{path}` → `200` → `UpdateProductsResponse.data` → `ProductCreateOutputDto` (same as `CreateProductsResponse.data`; no `categories`, `assets`, `thumbnail`); appendix → "Update a product" |
| F2 | Link row: "DELETE on a link, such as `/products/{identifier}/-/link/product-categorizations/product_category_id/{id}`" | `fumadocs/upstream/openapi-v3.json` → `paths['/api/v3/products/{product_identifier}/-/link/product-categorizations/product_category_id/{product_category_id}']` |
| F3 | Attribute row: added "On a variant that overrode its parent's value, the parent's value shows again". The `warn` callout "Erasing an override doesn't bring back the parent's value" became `info`, "Erasing an override brings back the parent's value": "If a variant overrides a value it inherits from its parent, DELETE on the attribute's path removes the override, and the variant shows the parent's value again. The variant's `attribute_sources` says where its values come from: `overwritten` lists `attributes.<label>` while the override is in place, and `inherited` lists it again after the DELETE. Test on a disposable record before you rely on this across a catalog." Dropped "Sending `null` … has the same result". Hidden flag rewritten to cite FB-075, FB-021, and FB-078 and the beta retest (D19). | Appendix → "Read and restore an inherited value"; `ProductAttributeSourcesOutputDto` (`inherited`, `overwritten`) |

#### Not changed

- **F4:** not applicable. The page lists none of the removed fields; the reference overlays handle them.
- **F5:** not applicable. Relationship directions belong on the data model and endpoint mapping pages.
- **F6:** not applicable. The page states no limits.
- **F7:** not applicable. Bulk is covered on the migration overview (page 3) and Update and delete records.

#### Flags

Added: FB-078 · Updated: FB-021 (appendix answer, still open), FB-075 (raised again here) (details in [`feedback-flags.md`](feedback-flags.md))

#### Reply to David

```text
Thanks, David. I've updated Responses and updates in the migration guide (still staged):

- D2: the response table, the examples and the "Updates return the updated record" section now say PATCH returns 200 with the updated record in data, also on a single field. For products, data has the same fields as a create, so the page tells readers to read the record back only if they need expanded relations such as categories or assets.
- D3: the link example in the deletion table uses the new /-/link/product-categorizations/ route.
- D6: deleting a variant's override now brings back the parent's value, and the callout explains how attribute_sources shows the change. I dropped the line saying null works the same way, since the appendix only tests DELETE.
- D4, D5 and D7 don't touch this page: it lists no removed fields, relationships or limits. Bulk is covered on the migration overview, which I'm updating next.

Open questions
- Same as on Update and delete records: is restoring the inherited value new since attribute_sources? Our October test found the variant left empty.
- On a variant, does PATCH with null on an overridden attribute also bring back the parent's value now, or does it still leave no value?
```

---

## API V3 beta: answers to the December questions (multi-page)

**Pages:** `reference/v3/index.mdx`, `reference/v3/updates-and-deletes.mdx`, `reference/v3/authentication.mdx`, `reference/v3/rate-limits.mdx`, `guides/updating-products-in-bulk.mdx`, `guides/exporting-your-full-catalog.mdx`, `guides/migrating-to-v3/index.mdx`, `guides/migrating-to-v3/responses-and-updates.mdx`, `guides/migrating-to-v3/endpoint-mapping.mdx` (all under `fumadocs/content/docs/`), and the overlays `ops/products.yaml`, `ops/family-attributes.yaml`, `ops/accounts.yaml`, `ops/bulk.yaml`, `00-fixes.yaml` · **Page types:** Reference, How-to

### Run 2026-12-07

**Feedback from:** David, Slack reply (2026-12-07) to our December questions (inheritance, field paths, link routes, accounts, bulk, rate limits, assets, relationships, MCP), plus a request to label API V3 as Beta with an MCP-style callout on the overview.
**Approved by the user:** all (F1-F10)

#### Feedback items

| # | Feedback (short) | Type | Location | Verdict | Outcome |
|---|---|---|---|---|---|
| F1 | DELETE restores the parent value; PATCH null is stored on a variant | Factual | `ops/products.yaml` Delete/Update a product field; Update and delete records lines 15, 105; Responses and updates line 222 | Supported (Plytix Dev tests; our 2026-10-15 test predates `attribute_sources`) | Applied |
| F2 | Field paths for label, status, gtin, thumbnail_id | Factual | `ops/products.yaml` Get/Update/Delete a product field; Update and delete records line 108 | Supported (Plytix Dev API) | Applied |
| F3 | Family-attribute link responses: association row; async writes | Factual | `ops/family-attributes.yaml` | Supported (Core spec, per David) | Applied |
| F4 | Accounts: auth-context distinct; Users and memberships > Read; relative paths | Factual / Scope | `reference/v3/authentication.mdx`; `ops/accounts.yaml` | Supported | Applied (auth-context wording already aligned) |
| F5 | Bulk: job lookup only; 202 with bulk_job_id; repeated _fields; 409; 422 body; API-only | Factual / Scope | `guides/updating-products-in-bulk.mdx`; `ops/bulk.yaml`; `00-fixes.yaml` | Supported | Applied (job search/cancel and API-only already aligned) |
| F6 | Leave quotas and bulk counting out | Scope | `reference/v3/rate-limits.mdx` lines 16-21; `guides/exporting-your-full-catalog.mdx` line 421 | Supported (D7) | Applied |
| F7 | downloaded_from request, url response; no asset-to-category writes | Factual / Scope | `guides/migrating-to-v3/index.mdx` lines 32, 139-140; `endpoint-mapping.mdx` lines 180-181 | Supported | Applied (asset fields already aligned) |
| F8 | Relationships: to outgoing, from incoming; no write routes or properties | Factual / Scope | Spec descriptions; `upstream/visibility.yaml` | Already aligned | No change |
| F9 | MCP Versions note stays in draft; API V3 stays staged | Scope | `internal-drafts/guides/mcp/change-history.md`; `fumadocs/hidden-content.json` | Already aligned | No change |
| F10 | Label API V3 as Beta; MCP-style callout on the overview | Scope | `reference/v3/index.mdx` line 8 | Supported | Applied (labels already "V3 (Beta)") |

#### Applied changes

| # | Change made | Source |
|---|---|---|
| F1 | Delete a product field: "deleting the value removes the override, and the variant shows the parent's value again. `attribute_sources.inherited` lists the attribute again." Update a product field (Text): "On a variant, `null` is stored as the variant's own value instead, and the attribute stays in `attribute_sources.overwritten`." Same warning added to Update and delete records (key points, inheritance callout) and Responses and updates (callout); that page's FLAG records the confirmation. | David, 2026-12-07, item 1; appendix "Read and restore an inherited value" |
| F2 | Get a product field: `label`, `status`, `gtin` return the value, `thumbnail_id` an array when set. Update a product field: takes `label`, `status`, `gtin`, `thumbnail_id`, or `attributes/<label>`; `null` on `thumbnail_id` clears the thumbnail. Delete a product field: `label` and `gtin` return `204`; `status` and `thumbnail_id` return `405`; the `405` description covers both cases. Update and delete records line 108 lists the same. | David, 2026-12-07, item 2 |
| F3 | Family-attribute link: `201` (POST), `200` (GET, PATCH) examples with `product_family_id`, `product_attribute_definition_id`, `level` and sample IDs; PATCH gains the read-lag note. | David, 2026-12-07, item 3 |
| F4 | Authentication: "Account managers can also set **Users and memberships** to **Read**…" and a link to Get your user, account, and scopes ("Any valid token can call it, without an extra permission."). Users and memberships operations: "when you create the token, set **Users and memberships** to **Read**". The five Accounts operations set `servers: [{url: /}]`; the STG-002 patch (`patches/fumadocs-openapi+11.4.3.patch`, README updated) renders a root-relative server as a bare path. | David, 2026-12-07, item 4; Access Model |
| F5 | Guide: `409` with `AlreadyExists` and no `bulk_job_id` for a reused `external_reference` (body field description and troubleshooting accordion); captured `422` body (SKU `GF-Basket-XXL`); "Repeat `_fields` for each field, because a comma-separated list such as `_fields=id,state` returns `400`"; "The same token can read the bulk job"; FLAG comment rewritten. Reference: PATCH `422` example and a `409` response (declared in `00-fixes.yaml`, BULK-3); the page shows the `422`, since `scripts/api/lib/responses.mjs` keeps one error per page; Get a bulk job notes the repeated `_fields`. | David, 2026-12-07, item 5 |
| F6 | Rate limits: the two windows, the plan pairs, and "every request counts as one hit" removed; "To find the limits for your account during the V3 beta, ask your account manager."; FLAG comment records the removal. Export guide: `LIMITS` described as example values, with a code comment saying the same. | David, 2026-12-07, item 6; D7 |
| F7 | Migrating to V3: "assets to categories" removed from the "Move these to V3" row and the two asset-category rows removed from step 5. Endpoint mapping: asset-to-category and asset-from-category rows read "Not in the V3 beta. Keep on V1". | David, 2026-12-07, item 7 |
| F10 | V3 overview callout is now `info`: "To enable the API V3 beta for your account, contact your account manager. The V1/V2 APIs remain available as the legacy API: see the V1/V2 (Legacy) reference." | David, 2026-12-07, beta request; MCP overview callout |

`npm run api:build` passes, with the same warnings as before these changes (159, 50 of them lint). `npm run api:test` passes (21/21). `npm run test:code-samples` has 2 failures in the bash backslash round-trip tests (`lib/code-samples.ts` is unchanged by this run).

#### Not changed

- **F8:** already aligned: `ProductOutputDto` describes `product_relationships_to` as outgoing and `product_relationships_from` as incoming, and the 24 relationship link operations are `pending`.
- **F9:** already aligned: the held draft names the Plytix user and the MCP client, and V3 is hidden through `hidden-content.json`. FB-074 stays held.
- **F4 (auth-context wording), F5 (job search and cancel, API-only), F7 (`downloaded_from`, `url`), F10 (sidebar and version label):** already aligned.

#### Flags

Added: FB-079, FB-080 · Resolved: FB-021, FB-075, FB-076, FB-078 · Updated: FB-074, FB-077 (details in [`feedback-flags.md`](feedback-flags.md)). `fumadocs/overlays/QUESTIONS.md` records the answers on LINK-1, REL-24, ASSET-26, BULK-1, BULK-3, BULK-5, ACCT-1, and ACCT-3.

#### Follow-ups on other pages

- `guides/migrating-to-v3/endpoint-mapping.mdx`, "Linking and unlinking": the product-category and attribute-group rows still show the pre-December routes, and one links to `/reference/v3/product-attributes/link-product-attribute-group`, a page deleted in `adfd4f8`. Not part of David's points; not changed.
- When V3 is published: restore the "V3 (Beta)" card on the reference index and add a homepage V3 card with the Beta badge (`feedback-flags.md`, Plytix MCP follow-ups).
- Before the Accounts pages leave staging: set the real host (FB-080); the playground on those pages sends to the docs host while the server is relative.

#### Reply to David

```text
Thanks, David. I've applied your answers to the staged API V3 docs, in the order of your points:

- 1. Inheritance: the docs now say to use DELETE on the variant's attribute path to restore the parent value, and warn that PATCH null on a variant is stored as the variant's own value. The "Delete a product field" reference, which still said the opposite, is fixed too.
- 2. Field paths: "Get", "Update" and "Delete a product field" now cover label, status, gtin and thumbnail_id, including the 405 on DELETE for status and thumbnail_id, and clearing the thumbnail with PATCH null.
- 3. Link responses: the family-attribute link reference shows the association row (product_family_id, product_attribute_definition_id, level) on create, read and update, with a note on the short delay. Category and attribute-group links have no example.
- 4. Accounts: auth-context is described as open to any valid token, and the Authentication page now links to it. The users and memberships pages and the Authentication page tell account managers to set Users and memberships to Read. The Accounts code samples now use relative paths such as /api/v3/users.
- 5. Bulk: the guide keeps job lookup only and stays API-only. It now shows the 409 for a reused external_reference, your captured 422 body (with our sample SKU), and that _fields must be repeated, since a comma-separated list returns 400.
- 6. Rate limits: the V3 Rate limits page no longer lists the V1/V2 quotas or says each request counts as one. It tells readers to ask their account manager, and the export guide calls its limits example values.
- 7. Assets: the docs already used downloaded_from on create and url in responses. The asset-to-category link examples are gone from the migration pages, and Endpoint mapping marks them as not in the V3 beta.
- 8. Relationships: no change needed. The spec already describes "to" as outgoing and "from" as incoming, and the new write routes and properties stay out.
- 9. MCP Versions: the note stays in draft until you confirm the production rollout. It already names the Plytix user and the MCP client, not the model. The API V3 docs stay staged for the beta retest.
- Beta label: the V3 overview now opens with an "API V3 is in beta" note: "To enable the API V3 beta for your account, contact your account manager." The sidebar already reads "V3 (Beta)", and when V3 goes live its homepage card gets the same Beta badge as the MCP.

Open questions:
- Do bulk create and delete also return 409 for a reused external_reference, and 422 for an SKU that already exists or an unknown ID?
- Which bulk job states are final, how many logs does a job keep, and can the spec declare the summary keys?
- Which membership roles count as account managers, and does a Full access token include Users and memberships?
- Which host will serve the Accounts endpoints in production? Relative paths work for the beta draft, but the pages need the host before they go live.
- What do the product-category and attribute-group link routes return in data?
```

