# Upstream spec changes

What changed in each Plytix V3 spec drop, compared with the one before. Newest first. Written by hand after `npm run api:intake`; the drift report (`reports/api-drift.md`) lists what the overlays need.

## 2026-12-03 (received 2026-12-04)

`openapi_pimv3_20261203 (Latest spec).json`, sent by David on Google Drive with the December plan (`materials/project-references/brief/2026-12-04-david-december-update.md`). Compared with the 2026-10-19 spec: 153 → 183 operations, 69 added, 39 removed.

### Matches David's message

- **PATCH returns `200` with the updated record in `data`** on all 26 PATCH operations (record and field path), for products, assets, product and asset categories, asset lists, product relationship types, product families, product attribute groups, channels, connections, e-catalogs, import profiles, and PDF catalogs. The new `Update<Entity>Response` schemas wrap the create output DTO. DELETE still returns `204`.
- **Family attribute routes use `product_attribute_definition_id`**, as a literal path segment. The path parameter itself is named `{attribute_identifier}` (see "Not in David's message" for the route shape).
- **Relationship field descriptions are swapped:** `ProductOutputDto.product_relationships_to` is now "Outgoing product relationship edges" and `product_relationships_from` "Incoming" (the 2026-10-19 spec had them the other way round).
- **`attribute_sources` is new** on `ProductOutputDto` and `ProductCreateOutputDto` (`ProductAttributeSourcesOutputDto`: `inherited`, `overwritten`, `completeness`, `formula`, each a list of attribute labels). `overwritten_attributes` and `num_variations` are gone.
- **Removed fields:** assets lose `content_type`, `file_size`, `checksum`, `extension`, `file_type`, `file_modified`, `path`, `n_catalogs`, `n_products`, `public`, and `status` (and `downloaded_from` from the output); product and asset categories lose `path`, `slug`, and `n_children`.
- **Bulk:** `POST`, `PATCH`, and `DELETE /api/v3/-/bulk/products` are in the baseline, plus `PATCH` and `DELETE /api/v3/-/bulk/products/{path}`. The `202` response is untyped (`schema: {}`), and there's no job lookup, as David said. The Product Bulk and Bulk Jobs supplements type them.

### Not in David's message

- **Link routes are restructured** as `/<entity>/{id}/-/link/<link-entity>/<key>/{value}`, each with `GET`, `POST`, `PATCH`, and `DELETE`, reachable from both sides:
  - Product categories: `/products/{product_identifier}/-/link/product-categorizations/product_category_id/{product_category_id}` and `/product-categories/{product_category_id}/-/link/product-categorizations/product_id/{product_identifier}`. Replaces `POST /products/{identifier}/categories` and `DELETE /products/{identifier}/categories/{id}` (public). The link body takes an optional 1-based `order`.
  - Family attributes: `/product-families/{product_family_id}/-/link/product-family-attributes/product_attribute_definition_id/{attribute_identifier}` and `/product-attribute-definitions/{attribute_identifier}/-/link/product-family-attributes/product_family_id/{product_family_id}`. Replaces the nine `/product-families/{product_family_id}/attributes...` operations and `GET /family-attributes` (all public). The body takes an optional `level`; without it the attribute links at `no_level`.
  - Attribute groups: `/product-attribute-groups/{product_attribute_group_id}/-/link/product-attribute-groupings/product_attribute_definition_id/{attribute_identifier}` and the mirror from the attribute definition. Replaces `POST /product-attributes/{identifier}/groups` and `DELETE /product-attributes/{identifier}/groups/{id}` (public).
  - Product relationships: four orderings from the product (`product_relationship_type_id` and `to_product_id` or `from_product_id`, either order) and two from the relationship type (`to_product_id` and `from_product_id`, either order). Replaces the three `/products/{product_identifier}/product_relationship_types` operations (pending). The link body takes optional `properties`. David's message says the relationship routes haven't changed; the spec says they have.
- **Renames:** `/product-attributes` → `/product-attribute-definitions` (8 operations; ATTR-30, FB-065), `/pim-product-lists` → `/product-lists` (8 operations; the old ones were `removed`).
- **Product link routes removed:** channels, e-catalogs, and product data sheets (`internal`), and the `channels`, `ecatalogs`, and `product_data_sheets` fields on the product.
- **Expansion fields with hyphens:** `product-categorizations` on products and product categories, `asset-categorizations` on assets and asset categories, `product-family-attributes` on families and attribute definitions, `product-attribute-groupings` on attribute groups and definitions. They replace `family_attributes` and `attribute_labels`.
- **Other schema changes:** `order` added to category and attribute-group create and update inputs; `AssetCreateInputDto` takes `downloaded_from` instead of `url`; attribute definitions lose `status`, date attributes lose `include_time`, formula attributes lose `formula` (output gains `formula_attribute_labels`); e-catalogs lose `password_required` and `password`; `ProductUpdateInputDto` gains `sku`; product family create no longer takes `attributes`, `parent_attributes`, or `variant_attributes`.
- **Description updates the overlays override:** `AssetCreateInputDto`, `ProductAttributeGroupCreateInputDto`, `ProductAttributeGroupUpdateInputDto`, `ProductCreateDto`, `ProductUpdateInputDto` (UPSTREAM_CHANGED).
- **Stale visibility keys:** the build warns about entries for operations no spec has had since before 2026-10-19 (`/relationships`, `/products/{product_id}/relationships...`, `/related-products`, `/product-relationships`). Clean them up with this drop.

### First dry-run build (2026-12-04)

Fails with 377 blocking items: 301 ZERO_MATCH (mostly overlays on the renamed or restructured routes and the removed fields), 5 UPSTREAM_CHANGED, 69 unclassified operations, and 2 broken internal links to the removed product-category link pages.

### Overlays brought up to date (2026-12-04)

`npm run api:build` passes: 85 public operations, all described, with clean operationIds; 17 held for review, 40 pending. What changed:

- **Link routes:** product to category (`ops/products.yaml`), group to attribute (`ops/product-attribute-groups.yaml`; the pages moved from `product-attributes/`), and family to attribute (`ops/family-attributes.yaml`, rewritten for 4 operations; list, search, by-URL, and field routes are gone). The old operationIds are kept. `00-fixes.yaml` declares their errors and the envelope `422` (LINK-1). Mirror routes are `review`, relationship links `pending` (REL-24).
- **PATCH `200`** on every record and field route, and the 204 notes marked superseded.
- **Removed fields:** 68 schema actions for fields the spec dropped are deleted. `family_attributes` is now `product-family-attributes`; asset create takes `downloaded_from` (ASSET-26); products can change `sku` (PROD-22); groups take `order` on create (GRP-25).
- **Bulk and Accounts:** `ops/bulk.yaml` (create, update, delete in bulk; get a bulk job) and `ops/accounts.yaml` (auth context, users, memberships), with the `bulk` and `accounts` nav groups. `00-fixes.yaml` declares the auth-context `401` (ACCT-4).
- **Redirects:** the removed family-attribute and attribute-group link pages redirect to their replacements (`redirects.json`).
- **Accepted** the 6 UPSTREAM_CHANGED descriptions after review (`npm run api:accept`).
- **Tests:** `npm run api:test` passes (21). The fixtures no longer assume the October baseline.

Hand-written pages that still describe the old routes or `204` go through the December feedback-corrector pass (Phase 4 of the plan).
