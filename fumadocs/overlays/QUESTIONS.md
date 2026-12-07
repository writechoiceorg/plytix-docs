# Open questions for the Plytix dev team: V3 spec

Questions and spec-vs-live discrepancies raised while enriching the V3 OpenAPI spec through overlays. The format matches `materials/project-references/brief/Questions for the Plytix Dev Team.md`, which holds the earlier rounds; that file is source material, so new questions go here.

Every fix in `00-fixes.yaml` cites one of these IDs through `x-plytix-question`. When Plytix fixes an item upstream, the build fails with `REDUNDANT_FIX` on the matching patch: delete the patch and record the answer below.

## OpenAPI spec

### OAS-1

- **Observed:** In `openapi_pimv3_20261002 (Latest spec).json`, 37 operations use path variables they don't declare as parameters (`{product_id}`, `{relationship_id}`, `{related_product_id}`, `{product_family_id}`, `{attribute_id}`, `{id}`, and on the nested routes also `{identifier}`/`{path}`). 21 of them are public: every nested `products/{product_id}/relationships/...`, `product-families/{product_family_id}/attributes/...` and related-products route. That makes the spec invalid OpenAPI (Redocly `path-parameters-defined`), and the docs can't show those parameters. We add them in our overlay as required `string` path parameters.
- **Update (2026-10-23, 2026-10-19 spec):** Down from 37 to 25 operations, only because the relationship routes were removed (REL-23). Still undeclared: the 9 nested `product-families/{product_family_id}/attributes/...` routes and all 16 link routes (`/products/{identifier}/categories`, `/product-attributes/{identifier}/groups`, and so on), 13 of them public. The overlay fixes stay.
- **Question:** Can the FastAPI routes declare these parameters (for example, `Path()` arguments instead of reading them from the raw request), so they appear in the generated spec with their real types? Are any of them something other than a 24-character ObjectId string?

| Plytix response |
| :---- |
| 2026-12-04, December 3 spec: every public operation declares its path parameters, including the new link routes. WriteChoice: the OAS-1 fixes are gone from `00-fixes.yaml`. |

### OAS-2

- **Observed:** The spec has no `servers` entry and no `securitySchemes`. We add bearer auth in our overlay (verified live). We leave `servers` empty because `https://pim.plytix.com/api/v3` isn't confirmed as the production V3 base URL yet (`config/api-testing.config.md` quirk #103, open question #35).
- **Update (2026-10-23, 2026-10-19 spec):** Unchanged: still no `servers` and no `securitySchemes`.
- **Update (2026-10-23, V3 auth guide):** Plytix's authentication guide (`materials/api-references/v3-reference/API V3 - Authentication guide (23_10_2026).md`) uses `https://pim.plytix.com/api/v3` in its example, so the docs now state it as the V3 base URL. It's still untested live with a production V3 access token. The guide also confirms the bearer scheme, with tokens created in the **API v3** tab.
- **Question:** Can the generated spec declare the production server and the bearer security scheme? Which base URL should customers use for V3?

| Plytix response |
| :---- |

### OAS-3

- **Observed:** Spec drops arrive as a new dated file (`openapi_pimv3_YYYYMMDD.json`) sent by hand.
- **Update (2026-11-05):** Plytix now publishes the spec at `https://pim.dev.plytix.com/api/v3/openapi.json`. Without credentials it returns `401`, so CI can't download it yet. `.github/workflows/api-spec.yml` now has a weekday schedule that takes in the spec from the repo variable `V3_SPEC_URL`, sending the secret `V3_SPEC_TOKEN` as a Bearer token if it's set. It stays off until the variable is set.
- **Question:** How often will the spec change (per release, or ad hoc)? Can you publish it at a stable URL (or attach it to each release), so our CI can pick up new versions automatically? How should our CI authenticate to `pim.dev.plytix.com/api/v3/openapi.json`: a V3 access token (which permissions, and who owns it), or another method? Will the production spec be published at `pim.plytix.com/api/v3/openapi.json`, and should the docs follow dev or production?

| Plytix response |
| :---- |
| 2026-11-09, David (Slack): "The Dev URL isn't working for us either, and I've flagged it internally. The build authentication method and the production spec URL are still open. In the meantime, please use the spec snapshot we shared on October 27 as the build input." WriteChoice: we don't have an October 27 file in the repo yet (the newest is `openapi_pimv3_20261019`, received October 23). Once it's saved, take it in with `npm run api:intake -- <file>`. CI stays off. |

### OAS-4

- **Observed:** `upstream/visibility.yaml` (seeded from "Plytix API v3 - endpoint visibility.xlsx") marks 16 sub-resource link operations as `pending`, for example `POST /api/v3/products/{identifier}/categories`. They aren't in the sheet, so they stay out of the docs.
- **Update (2026-10-22):** under the 16 Oct 2026 handoff ("dedicated association operations"), the product-category and attribute-group link routes are now `public`, and the product channel, e-catalog and PDF catalog link routes are `internal`. The asset category, asset static list and product static list link routes stay `pending` (product lists: PROD-18).
- **Question:** Which of the 16 link operations are public? Going forward, who owns the visibility decision for new operations, and would you rather filter internal operations out of the exported spec yourselves?

| Plytix response |
| :---- |

### OAS-5

- **Observed:** Every operation declares `401` with the `OperationResponse` envelope (`data`/`errors`), but the PIM host returns `401 {"detail": "Unauthorized"}` (`List Products.bru` "401 - Following next_page Verbatim Drops Auth", 2026-10-01; quirk #92). We document the live body.
- **Update (2026-10-23, 2026-10-19 spec):** Unchanged: `401` still declares the `OperationResponse` envelope.
- **Question:** Should the `401` body move to the standard envelope, or should the spec declare `{"detail": string}` for `401`?

| Plytix response |
| :---- |

### OAS-6

- **Observed:** Two parameter declarations don't match how the API is called. `_sort_by` is declared as a single string, but repeating it sorts by several fields (FB-009). `filters` is declared as one object parameter, but a query parameter literally named `filters` returns `400 "Field 'filters' does not exist"` (quirk #116); each filter is its own query parameter.
- **Update (2026-10-23, 2026-10-19 spec):** Half fixed. `_sort_by` is now an array of strings ("Several fields sort in the order given"), matching FB-009. `filters` is still declared as an object parameter, though its description now reads "Any other query parameter is a filter."
- **Question:** Can `_sort_by` be declared as an array (`explode: true`), and can the filter grammar be described without a parameter named `filters` (for example, through the operation description only)?

| Plytix response |
| :---- |

### OAS-7

- **Observed:** The `Pagination` schema declares `next_page` and `previous_page` as `string | null`, but the API leaves a key out when it doesn't apply and never sends `null` (quirk #91). The links also use `http://` and redirect, which can drop the `Authorization` header (quirk #92).
- **Update (2026-10-23, 2026-10-19 spec):** Unchanged: `next_page` and `previous_page` are still `string | null`.
- **Update (2026-11-20, staging audit NEW-002):** The export guide treated a missing or `null` `pagination` as the last page, so a truncated response could end an export as a success. The guides now treat `{}` or a `pagination` without `next_page` as the end, and a missing or `null` `pagination` as an incomplete response to retry. Please confirm every search response always carries a `pagination` object.
- **Update (2026-11-23, Plytix):** Every search response Plytix tested had `pagination`. With exactly two matches and a page size of 1, page 2 still had `next_page`; following it returned `200` with `data: []` and only `previous_page`. Requesting the next page over HTTPS on the same host worked. The Pagination table and the export guide now show that extra empty page; the missing-or-`null` safeguard stays. Still open: `https` links and the nullable keys in the schema.
- **Question:** Can the schema mark both keys as optional strings (not nullable), and can the links use `https://`?

| Plytix response |
| :---- |

### OAS-8

- **Observed:** Every operation declares `402 Payment Required`. We've never seen it.
- **Update (2026-10-23, 2026-10-19 spec):** Unchanged: `402` is still declared, now on 147 operations.
- **Question:** When does the V3 API return `402`, and what does the body look like?

| Plytix response |
| :---- |

## Products

### PROD-12

- **Observed:** A SKU works as the identifier on `GET /api/v3/products/{identifier}` (quirk #86). We haven't tested it on `PATCH` or `DELETE`, so the reference only promises the 24-character ID there.
- **Question:** Do `PATCH` and `DELETE /api/v3/products/{identifier}` accept a SKU as well? If so, what happens when a SKU looks like an ID?

| Plytix response |
| :---- |

### PROD-13

- **Observed:** The spec declares `409 Conflict` on `PATCH /api/v3/products/{identifier}`, but no field in the update body is unique (`sku` isn't patchable).
- **Update (2026-10-23, 2026-10-19 spec):** Unchanged: `409` is still declared.
- **Question:** What triggers `409` on a product update?

| Plytix response |
| :---- |

### PROD-14

- **Observed:** `PATCH /api/v3/products/{identifier}` replaces the whole `attributes` map: a custom attribute left out of the map is removed (quirk #85, FB-019). We document this as current behavior.
- **Question:** Is the replacement intended, or will the root PATCH merge `attributes` like it merges top-level fields?

| Plytix response |
| :---- |

## Assets

### ASSET-5

- **Observed:** `POST /api/v3/assets` with `url` is verified live. The `content` + `filename` form is documented from the spec only: we haven't been able to test it yet.
- **Question:** For `content`, is plain base64 expected, or is a `data:<type>;base64,` prefix accepted (V1 required stripping it)? What are the size and file-type limits? What does the API return when Plytix can't download a `url`? Without `filename`, how is a URL asset named?

| Plytix response |
| :---- |

### ASSET-6

- **Observed:** The spec declares `409 Conflict` on `POST /api/v3/assets`, but assets aren't deduplicated: repeating a request creates a second asset (`bruno-collection/09-Assets/README.md`).
- **Update (2026-10-23, 2026-10-19 spec):** Unchanged: `409` is still declared.
- **Question:** What triggers `409` on asset creation?

| Plytix response |
| :---- |

## Product categories

### CAT-1

- **Observed:** `DELETE /api/v3/product-categories/{identifier}` returns `204`, and the category then returns `404` (quirk #20). We haven't deleted a category that has subcategories. In V1, deleting a category also deleted all its subcategories. Plytix's feedback sheet (PM-61, `materials/Plytix - WriteChoice documentation actions _ 19 October 2026.xlsx`) records a Dev reproduction: deleting a parent returned `204`, deleted its child and grandchild, left an unrelated category, and kept the product with those category links removed. The delete page now warns about this, dated and scoped to that test.
- **Question:** Is the subtree delete the intended V3 behavior on production accounts, so the warning can drop its "Dev test" qualification?

| Plytix response |
| :---- |

### CAT-2

- **Observed:** Not tested: deleting a category that has products assigned to it.
- **Question:** Are the products unlinked automatically? Does the delete ever fail because products use the category (V1 returned `409` when a Brand Portal used it as a root category)?

| Plytix response |
| :---- |

### CAT-3

- **Observed:** Not tested: a second `DELETE` on an ID that's already deleted.
- **Question:** Does a repeated delete return `404`, or `204` again?

| Plytix response |
| :---- |

### OAS-9

- **Observed:** Search responses return timestamps without a timezone offset, such as `"created": "2026-09-08T14:56:38.319000"` (`List Products.bru`), and assets return `"file_modified": "2026-09-22T00:00:00"`. Create responses include one (`+00:00`). The spec declares `format: date-time`, which requires an offset, so the live search examples don't validate.
- **Update (2026-10-23, 2026-10-19 spec):** Unchanged: timestamps are still `format: date-time`.
- **Question:** Are timestamps without an offset UTC? Can every response include the offset so they match `date-time`?

| Plytix response |
| :---- |

### PROD-15

- **Observed:** Sending `parent_id` and `product_family_id` in the same `PATCH /api/v3/products/{identifier}` returns `422 "product data validation failed"` (quirk #82). On create, a variant inherits its parent's product family (quirk #98). We haven't tested a `PATCH` that sets only `parent_id` to a parent in a different product family.
- **Question:** When a product moves under a parent in another product family, does it take the new parent's family, keep its own, or fail?

| Plytix response |
| :---- |

### OAS-10

- **Observed:** Most nested and field routes declare no request body, even for `POST` and `PATCH`, and their success responses have an empty schema (`{}`). Examples: `POST /api/v3/product-families/{product_family_id}/attributes` (the body is `FamilyAttributeLinkInputDto`, found only through a `422`), `PATCH .../attributes/{attribute_id}`, and `POST`/`PATCH /api/v3/products/{identifier}/{path}`. We add the bodies we know in our overlay: the family-attribute link body was verified through `201` and `422` responses, the product link body through `201`, and the family-attribute PATCH body is inferred (every PATCH returned `403`).
- **Update (2026-10-23, 2026-10-19 spec):** Partly fixed. `ProductRelationshipLinkInputDto` is now declared, used by `POST /api/v3/products/{product_identifier}/product_relationship_types`. The generic `POST /products/{identifier}/{path}` is gone (PROD-21). The family-attribute `POST` and `PATCH` still declare no body, and `FamilyAttributeLinkInputDto` still isn't in the spec.
- **Question:** Can the spec declare these request bodies and typed success responses, including `FamilyAttributeLinkInputDto` and `ProductRelationshipLinkInputDto`?

| Plytix response |
| :---- |

### PROD-16

- **Observed:** `DELETE /api/v3/products/{identifier}` returns `204`, and the product then returns `404`. We haven't tested deleting a parent that has variants, or what happens to records that point at the deleted product (category links, related-product rows). The help center says deleting a parent in the dashboard deletes its variants too.
- **Question:** Through the API, does deleting a parent delete its variants? Are links to the deleted product (for example in `/related-products`) removed?

| Plytix response |
| :---- |

## Product families

### FAM-2

- **Observed:** `DELETE /api/v3/product-families/{product_family_id}/attributes/{attribute_id}` returns `204`, and the link then returns `404`. The spec's `ProductFamilyUpdateInputDto` description says attribute membership changes propagate across the family's products and can delete values from variants, but we saw no job or `process_id`.
- **Question:** When an attribute is unlinked from a family, what happens to the values products in that family hold for it? Is the change applied immediately or in the background?

| Plytix response |
| :---- |

## Relationships

### REL-2

- **Observed:** On 2026-10-15, `POST /api/v3/products/{product_id}/relationships` and `POST .../relationships/{relationship_id}` returned `405`, `PATCH .../relationships/{relationship_id}` returned `422 "relationships: Extra inputs are not permitted"`, and `GET /api/v3/products/{product_id}/relationships` returned `404 "Field 'relationships' does not exist"` (FB-024). They worked on 2026-09-15. The nested related-products GETs still return empty results or `404` for links that exist (quirk #63; REL-1, "Fix in progress"). We've taken these 10 operations out of the docs until the contract is confirmed.
- **Update (2026-10-23, 2026-10-19 spec):** Superseded by REL-23: the 2026-10-19 spec removes these routes.
- **Question:** What's the current way to create and update a product's relationship links? Will the routes in the spec come back, and when will the nested related-products GETs be fixed?

| Plytix response |
| :---- |

### PROD-17

- **Observed:** `POST /api/v3/products/{identifier}/static_lists` with `{"id": "<list_id>"}` links a static list, and `DELETE .../static_lists/{id}` unlinks it (quirk #105). But every `/pim-product-lists` operation is `removed` from the public scope, so readers can't look up a list ID. The dedicated `/products/{identifier}/categories` and `/static_lists` link routes are also `pending` (OAS-4), while the generic `/products/{identifier}/{path}` routes we document do the same thing.
- **Update (2026-10-23, 2026-10-19 spec):** Partly answered. The generic `POST /products/{identifier}/{path}` is gone (PROD-21), so linking goes through the dedicated routes. Still open: whether the static-list link routes are public (OAS-4, PROD-18).
- **Question:** Is linking products to static lists part of the public V3 API? Should the docs describe linking through the dedicated routes (once public) or through the generic `{path}` routes?

| Plytix response |
| :---- |

### FAM-3

- **Observed:** The family-attribute field routes (`GET`, `PATCH`, `DELETE /api/v3/product-families/{product_family_id}/attributes/{attribute_id}/{path}`) have never been tested. Your FAM-1 answer suggests `DELETE` under an instance only makes sense for custom attributes and links.
- **Question:** What do these three routes do on a family attribute link? Does `DELETE` on a field such as `level` return `405`?

| Plytix response |
| :---- |

## Phase 3: open spec issues

### OAS-20

- **Observed:** `AssetListCreateInputDto` declares `if type == Static then query: null`, but every Static list returns a generated `query` (`[[{"operator":"in","field":"static_lists","value":["<own id>"]}]]`, quirk #34). Also, `_fields=type` on `GET /asset-lists` returns `400` although `type` is in `AssetListOutputDto` (quirk #77).
- **Update (2026-10-23, 2026-10-19 spec):** Unchanged: the DTO description still says `query` is only allowed for Smart lists.
- **Question:** Can the output schema describe the generated Static query? Should `type` be accepted in `_fields` on search?

| Plytix response |
| :---- |

### OAS-21

- **Observed:** Several field routes declare no request body and have never been tested, so we publish no body for them: `PATCH /api/v3/product-categories/{identifier}/{path}`, `/asset-categories/{identifier}/{path}`, `/asset-lists/{identifier}/{path}`, `/product-attributes/{identifier}/{path}`, and `/relationships/{identifier}/{path}`. On assets, attribute groups and product families the same route takes the new value on its own.
- **Update (2026-10-23, 2026-10-19 spec):** Partly fixed. Every `PATCH .../{identifier}/{path}` route now declares a JSON request body (untyped, `schema: {}`) and the same description: an object is merged into the field, any other value (string, number, boolean, list, `null`) replaces it. That answers "bare new value" from the spec, pending a live check (OAS-31). Still open: typed bodies.
- **Question:** Do these routes also take the bare new value? Can the spec declare their request bodies?

| Plytix response |
| :---- |

## Assets (Phase 3)

### ASSET-20

- **Observed:** `AssetStatus` declares `ACTIVE` and `DELETED`. Every asset we've seen was `ACTIVE`, and `DELETE /api/v3/assets/{identifier}` makes the asset return `404`.
- **Update (2026-10-23, 2026-10-19 spec):** Unchanged: `AssetStatus` still lists `ACTIVE` and `DELETED`.
- **Question:** When does an asset have `status: DELETED`? Does `GET /api/v3/assets` ever return such assets, and should integrations filter them out?

| Plytix response |
| :---- |

### ASSET-21

- **Observed:** The spec declares `409 Conflict` on `PATCH /api/v3/assets/{identifier}` and `PATCH .../{path}`, but the only patchable fields are `filename` and `alt_text`, and assets aren't deduplicated.
- **Update (2026-10-23, 2026-10-19 spec):** Unchanged: `409` is still declared on both routes.
- **Question:** What triggers `409` on an asset update? Must `filename` be unique?

| Plytix response |
| :---- |

### ASSET-22

- **Observed:** `DELETE /api/v3/assets/{identifier}` returns `204` and the asset then returns `404`. We haven't deleted an asset that a product uses as `thumbnail_id` or in a media or media gallery attribute.
- **Question:** What happens to those products' `thumbnail_id` and attribute values when the asset is deleted? Does the delete fail while `n_products` or `n_catalogs` is above zero?

| Plytix response |
| :---- |

### ASSET-23

- **Observed:** Your ASSET-4 answer says the bare-value body of `PATCH /api/v3/assets/{identifier}/{path}` is documented in the OpenAPI spec, but the 2026-10-02 spec declares no request body or description on that operation. We add the body in our overlay.
- **Update (2026-10-23, 2026-10-19 spec):** Partly fixed. The route now declares a JSON request body (untyped, `schema: {}`) and a description: an object is merged into the field, any other value replaces it. Still open: a typed body, and which `path` values it accepts.
- **Question:** Can the generated spec declare that request body? Which `path` values does it accept besides `filename` and `alt_text`?

| Plytix response |
| :---- |

### ASSET-24

- **Observed:** Linking an asset to an asset category or static asset list works only through `POST /api/v3/assets/{identifier}/categories` and `.../static_lists` (quirk #105), which are `pending`. The generic `/assets/{identifier}/{path}` route has no `POST`, so the docs show how to unlink an asset from a category but not how to link it.
- **Question:** Are the asset link routes public? Can they be added to the visibility sheet?

| Plytix response |
| :---- |

## Product and asset categories (Phase 3)

### CAT-20

- **Observed:** Re-creating a category with the same `name` returned `422 "Category <name> already exists"` (quirk #25a); your GEN-1 answer says conflicts are now `409`. A search returned two categories both named "Apparel & Accessories" (2026-09-22), so names aren't unique across the whole account.
- **Question:** What's the uniqueness scope of a category name (siblings, whole tree)? What's the exact `409` body? Does a `PATCH` rename to a taken name return `409` too?

| Plytix response |
| :---- |

### CAT-21

- **Observed:** Search returns every category in one flat list. In search results a top-level category has no `parent_id` key, while `GET /product-categories/{id}` returns `parent_id: null`. We haven't tested filtering by `parent_id`.
- **Question:** What's the supported way to get only top-level categories, or one category's direct children? Can search include `parent_id: null` for consistency?

| Plytix response |
| :---- |

### CAT-22

- **Observed:** Not tested: `PATCH` with `parent_id: null`, moving a category under one of its own descendants, and whether renaming or moving a category updates its subcategories' `path`. `order` isn't writable in either DTO.
- **Question:** What do these cases do? How is `order` set?

| Plytix response |
| :---- |

### CAT-23

- **Observed:** `PATCH` and `DELETE /api/v3/product-categories/{identifier}/{path}` have never been tested, and the PATCH route declares no request body.
- **Update (2026-10-23, 2026-10-19 spec):** The `PATCH` half is answered by the spec (OAS-21: the body is the new value, objects merge). Still open: what `DELETE` on a field does.
- **Question:** Does `PATCH .../{path}` take the bare new value? What does `DELETE` on a field such as `name` or `parent_id` do?

| Plytix response |
| :---- |

### CAT-40

- **Observed:** `DELETE /api/v3/asset-categories/{identifier}` returns `204`, then `404`. We haven't deleted an asset category that has subcategories.
- **Question:** Does deleting an asset category delete its subcategories? If not, what happens to them?

| Plytix response |
| :---- |

### CAT-41

- **Observed:** Not tested: deleting an asset category that has assets in it, or deleting the same ID twice.
- **Question:** Are the assets unlinked automatically, and does a repeated delete return `404` or `204`?

| Plytix response |
| :---- |

### CAT-42

- **Observed:** `PATCH /api/v3/asset-categories/{identifier}` with `parent_id` moves a category (2026-09-22). `null` hasn't been tested, and duplicate names returned `422` before your GEN-1 answer.
- **Question:** Does `parent_id: null` move a category to the top level? Are names unique among siblings or across the tree, and does a rename to an existing name return `409`?

| Plytix response |
| :---- |

### CAT-43

- **Observed:** The asset category field routes (`GET`, `PATCH`, `DELETE /api/v3/asset-categories/{identifier}/{path}`) have never been tested.
- **Question:** What do these routes accept, and what does `DELETE` on a field do?

| Plytix response |
| :---- |

## Asset lists

### LIST-20

- **Observed:** A Static asset list's members are set on each asset, not on the list (quirk #34). `POST /assets/{id}/static_lists` links one (quirk #105), but that route is `pending`, and `static_list_ids` is rejected on asset `PATCH` (quirk #104). No asset-lists operation returns a list's members.
- **Question:** Is adding assets to a static asset list part of the public V3 API, and through which route? How do you get the assets in a list through the API?

| Plytix response |
| :---- |

### LIST-21

- **Observed:** A list's `query` accepts `FilterModel` conditions with the `FilterOperator` enum (`like`, `text_search`, `len_eq`, `last_days`, `by_in`, and others). Only `eq`, `like`, `in`, and `!exists` were tested. The spec also allows relationship conditions, although assets have no relationships.
- **Question:** What does each operator do? Which asset fields can a condition use? Do relationship conditions mean anything on an asset list?

| Plytix response |
| :---- |

### LIST-22

- **Observed:** `DELETE /api/v3/asset-lists/{id}` returns `204`, then `404`. Not tested: what happens to the assets' static-list links, or to a Brand Portal that uses the list.
- **Question:** Are asset links removed automatically? Can the delete fail, or break a Brand Portal, when one uses the list?

| Plytix response |
| :---- |

### LIST-23

- **Observed:** `PATCH` and `DELETE /api/v3/asset-lists/{identifier}/{path}` have never been tested. We also haven't sent `query` in a `PATCH` to a Static list.
- **Update (2026-10-23, 2026-10-19 spec):** The `PATCH` half is answered by the spec (OAS-21). Still open: `DELETE` on a field, and replacing a Static list's `query`.
- **Question:** What do these routes do? Can a Static list's generated `query` be replaced, and what happens if it is?

| Plytix response |
| :---- |

## Product attributes and groups

### ATTR-20

- **Observed:** `GET /api/v3/product-attributes` with no filter returned attributes from two other accounts (2026-09-21/22). SEC-1 and the 2026-10-13 fix check (quirk #112) covered only `family-attributes`, `product-relationships`, and `related-products`; this endpoint was never retested. We publish it as scoped to your account.
- **Question:** Does `GET /api/v3/product-attributes` scope results to the caller's account now? Were the foreign records shared or system attributes, or a leak?

| Plytix response |
| :---- |

### ATTR-21

- **Observed:** The create body accepts 13 types (quirk #110). The response enum `AttributeType` also lists `MultilineAttribute` and `ProductAttribute`, and multiline was created successfully in 2026-09.
- **Update (2026-10-23, 2026-10-19 spec):** Unchanged: `AttributeType` still lists `MultilineAttribute` and `ProductAttribute`.
- **Question:** Can multiline (paragraph) attributes still be created through V3? When does a response show `type: ProductAttribute`?

| Plytix response |
| :---- |

### ATTR-22

- **Observed:** `DELETE /api/v3/product-attributes/{identifier}` returns `204`, then `404`. We haven't checked what happens to product values under its `label`, family links, or group membership.
- **Question:** Are those removed when the attribute is deleted, immediately or in the background? Is the delete refused while the attribute is in use?

| Plytix response |
| :---- |

### ATTR-24

- **Observed:** `DELETE /api/v3/product-attributes/{identifier}/{path}` has never been tested.
- **Question:** What does it do, which paths does it accept, and what does it return for required fields like `name`?

| Plytix response |
| :---- |

### ATTR-25

- **Observed:** `FormulaAttributeCreateInputDto` has both `formula` (untyped) and `formula_str`. No formula has been created yet, because the test account is at its limit of 2.
- **Update (2026-10-23, 2026-10-19 spec):** Unchanged: both `formula` and `formula_str` are still declared.
- **Question:** Which field should clients send, with what syntax? Is either required?

| Plytix response |
| :---- |

### ATTR-26

- **Observed:** When `label` is omitted on create, it took the value of `name`, tested only with names already in snake_case. `label` must match `^[a-z0-9_]+$` (quirk #109).
- **Question:** What happens when `label` is omitted and `name` has capitals or spaces? Is `label` unique per account, and what does a duplicate return?

| Plytix response |
| :---- |

### ATTR-27

- **Observed:** `PATCH /api/v3/product-attributes/{identifier}` accepts `options` for dropdown and multi-select attributes.
- **Question:** Does `options` replace the whole list? What happens to products whose value is an option you removed?

| Plytix response |
| :---- |

### GRP-20

- **Observed:** `ProductAttributeGroupUpdateInputDto` says `order` is patchable and out-of-range values are clamped. Our 2026-10-13 retest notes "only `name` is patchable" (quirk #108), but no `order` request was captured.
- **Update (2026-10-23, 2026-10-19 spec):** Unchanged: `order` is still in `ProductAttributeGroupUpdateInputDto`.
- **Question:** Is `order` patchable? Does changing one group's order shift the others?

| Plytix response |
| :---- |

### GRP-21

- **Observed:** `DELETE /api/v3/product-attribute-groups/{identifier}` returns `204`, then `404`.
- **Question:** What happens to the attributes in a deleted group? Can a group with attributes be deleted?

| Plytix response |
| :---- |

### GRP-22

- **Observed:** `PATCH /api/v3/product-attribute-groups/{identifier}/{path}` declares no request body. Live, a bare JSON string on `.../name` returns `204`. We add the body in our overlay.
- **Update (2026-10-23, 2026-10-19 spec):** Partly fixed: the spec now declares a JSON request body (untyped, `schema: {}`) with the field-route description (OAS-21). Our overlay keeps the typed body.
- **Question:** Can the spec declare the body?

| Plytix response |
| :---- |

### GRP-23

- **Observed:** `DELETE /api/v3/product-attribute-groups/{identifier}/{path}` has never been tested.
- **Question:** What does this route do, and which paths does it accept?

| Plytix response |
| :---- |

## Product families and relationship types (Phase 3)

### FAM-20

- **Observed:** `DELETE /api/v3/product-families/{identifier}` returns `204`, then `404`. We only deleted a family with no products.
- **Question:** What happens to the products in a family when the family is deleted? Is the delete refused while the family has products?

| Plytix response |
| :---- |

### FAM-21

- **Observed:** `PATCH /api/v3/product-families/{id}/name` with a raw JSON string renamed the family, but the spec declares no request body. `POST` on the same path returns `405 "POST is not allowed on this path."` for every field (quirk #67); we've left that operation out of the docs.
- **Update (2026-10-23, 2026-10-19 spec):** Fixed in the spec: `POST /api/v3/product-families/{identifier}/{path}` is gone, and the `PATCH` route declares a JSON body (untyped) with the field-route description (OAS-21). Still open: whether `name` is the only field it accepts.
- **Question:** Can the spec declare the PATCH body and drop `POST` from `/product-families/{identifier}/{path}`? Is `name` the only field the PATCH field route accepts?

| Plytix response |
| :---- |

### FAM-22

- **Observed:** `ProductFamilyOutputDto` and `ProductFamilyCreateOutputDto` declare the ID as `_id`, but every response returns `id`. We correct this in our overlay.
- **Update (2026-10-23, 2026-10-19 spec):** Unchanged: the family output schemas still declare `_id`. The overlay fix stays.
- **Question:** Can the family output schemas declare `id` instead of `_id`?

| Plytix response |
| :---- |

### FAM-23

- **Observed:** The spec says `_fields=family_attributes.*` on product families returns the family's attribute links. We've never tested it. Family records still carry `total_models`, though `/product-family-models` was removed (quirk #111).
- **Update (2026-10-23, 2026-10-19 spec):** Unchanged: `total_models` is still declared.
- **Question:** Does `_fields=family_attributes.*` work? What does `total_models` count now?

| Plytix response |
| :---- |

### REL-20

- **Observed:** `DELETE /api/v3/relationships/{identifier}` returns `204`, then `404`. We only deleted a type with no product links.
- **Update (2026-10-23, 2026-10-19 spec):** Superseded by REL-23: `/api/v3/relationships/*` is gone; the same question now applies to `DELETE /api/v3/product-relationship-types/{identifier}`.
- **Question:** When a relationship type that products use is deleted, are those links removed, or is the delete refused?

| Plytix response |
| :---- |

### REL-21

- **Observed:** `RelationshipStatus` declares `ACTIVE` and `DELETED`, but a deleted type returns `404`.
- **Update (2026-10-23, 2026-10-19 spec):** Superseded by REL-23: `RelationshipStatus` left the spec along with `/api/v3/relationships`.
- **Question:** Can a client ever see a relationship type with `status: DELETED`? If not, can `status` be left out of the public schema?

| Plytix response |
| :---- |

### REL-22

- **Observed:** `GET`, `PATCH`, and `DELETE /api/v3/relationships/{identifier}/{path}` are public in the spec, with no request body for `PATCH`. We've only seen the `400` that lists the fields.
- **Update (2026-10-23, 2026-10-19 spec):** Superseded by REL-23: `/api/v3/relationships/{identifier}/{path}` is gone. The new field-route description (OAS-21) answers the `PATCH` half for `/product-relationship-types/{identifier}/{path}`.
- **Question:** Does `PATCH .../name` take a bare string, like product families? What does `DELETE` on a field do?

| Plytix response |
| :---- |

### ATTR-28

- **Observed:** Every product attribute output schema (`TextAttributeGetOutputDto`, `ProductAttributeGenericCreateOutputDto`, and 28 more) declares the ID as `_id`, but attribute responses return `id` (`Create Text Attribute.bru`, `Get Product Attribute by ID.bru`). We correct this in our overlay, as for product families (FAM-22).
- **Update (2026-10-23, 2026-10-19 spec):** Unchanged: the attribute output schemas still declare `_id`. The overlay fixes stay.
- **Question:** Can the attribute output schemas declare `id` instead of `_id`?

| Plytix response |
| :---- |

## Field-audit handoff (16 Oct 2026)

Raised while applying `materials/api-references/endpoint-reviews/Plytix_API_v3_Writechoice_Reference.html` (the handoff) and the 8 Oct field audit PDF next to it. The handoff decides what's public; verified live behavior still decides how the API behaves.

### OAS-26

- **Observed:** The handoff excludes fields that the live API still returns, and that the spec still declares: `account_id` on every output; products' `num_variations` and `overwritten_attributes`; relationships' `relationship_label`; assets' `content_type`, `extension`, `file_size`, `file_type`, `file_modified`, `n_catalogs`, `n_products`, `public`, `status`, `checksum`, `path`, and `downloaded_from`; categories' `slug`, `n_children`, and `path`; attribute groups' `attribute_labels`; product families' `total_products`, `total_attributes`, and `total_models` (and `attributes`, `parent_attributes`, `variant_attributes` on create); attributes' `formula`. As of 2026-10-22 the docs hide all of them (overlay `remove` actions), so a reader who calls the API sees fields the reference doesn't list.
- **Update (2026-10-23, 2026-10-19 spec):** Partly fixed: `account_id` is gone from every output schema (OAS-31). Every other excluded field is still declared.
- **Question:** When will the API and the generated spec filter these fields out of public responses (and reject the excluded create fields)? Until then, should the docs say that responses can contain undocumented fields?

| Plytix response |
| :---- |

### OAS-27

- **Observed:** The handoff makes fields "excluded", but doesn't say whether they stay usable in filters and `_sort_by`. Examples: `extension` (we replaced our `extension` filter examples with `filename` and `created`), `num_variations` (confirmed sortable live, FB-009), `slug`, `n_children`.
- **Question:** Can clients still filter or sort by an excluded field? If not, will the request return `400`?

| Plytix response |
| :---- |

### OAS-28

- **Observed:** Several `400` errors list the record's fields verbatim, including excluded ones, for example `"Field 'products' not found. Available fields: ['id', 'account_id', 'assigned', 'content_type', ...]"` on `GET /assets/{id}/{path}`, and the same on categories, families, relationships and asset lists. We keep those messages verbatim in the error examples.
- **Question:** Will these messages be filtered to the public fields? If so, we'll update the examples.

| Plytix response |
| :---- |

### OAS-29

- **Observed:** `_fields=type` returns `400` on asset list search (quirk #77), and the handoff marks `type` as a default read field on asset lists and product lists. We keep the caveat in the docs.
- **Question:** Is this a bug that will be fixed? Does the same `400` apply to product lists?

| Plytix response |
| :---- |

### OAS-30

- **Observed:** The handoff lists "interface-oriented metadata" as pending, with no field list. The candidates we document today are `order` (categories, attribute groups), and `manual_sorting` and `sort_ascending` (dropdown and multi-select attributes).
- **Question:** Which fields count as interface-oriented metadata, and will any of them leave the public model?

| Plytix response |
| :---- |

### PROD-18

- **Observed:** The handoff treats product lists as public and a product's `static_lists` as expandable. The 13 Oct visibility sheet marked `/pim-product-lists` as removed, so the docs leave out the routes (`upstream/visibility.yaml`), the product link routes for `static_lists` (still `pending`), and `static_lists` on products (`schemas/products.yaml`).
- **Question:** Which decision is current? If product lists are public, we'll publish the routes and the expansion.

| Plytix response |
| :---- |

### PROD-19

- **Observed:** The field audit marks `sku` as editable, but `ProductUpdateInputDto` has no `sku` and rejects fields it doesn't declare (`422`). The docs say the update body doesn't accept `sku`.
- **Update (2026-10-23, 2026-10-19 spec):** Unchanged: `ProductUpdateInputDto` still has no `sku`.
- **Question:** Is editing `sku` planned? If so, what happens to references by SKU (for example `GET /products/{sku}`) after a change?

| Plytix response |
| :---- |

### PROD-20

- **Observed:** The handoff says an explicit `""` or `[]` is distinct from deletion. Live, a text attribute set to `""` or spaces, and a multi-select set to `[]`, are stored as absent: `[!exists]=true`, `[length]=0` and `[eq]=` return the same records (FB-015, confirmed by Plytix in PM-26). The docs describe the live behavior.
- **Question:** Which is the target? If empty values will be stored as distinct from absent ones, when, and how will filters tell them apart?

| Plytix response |
| :---- |

### CAT-24

- **Observed:** The audit makes `order` writable on create and edit for product categories, asset categories and attribute groups. No input DTO declares it for categories (CAT-22), and live `PATCH` on groups accepts only `name` (quirk #108, GRP-20). The docs don't document writing `order`.
- **Update (2026-10-23, 2026-10-19 spec):** Unchanged: `order` is still only in `ProductAttributeGroupUpdateInputDto`, not in the category DTOs or the group create DTO.
- **Question:** When will `order` be accepted, and on which operations? Does changing one record's `order` shift its siblings?

| Plytix response |
| :---- |

### ASSET-25

- **Observed:** The audit lists `url` as a default read field on assets, but live asset records have no URL field (FB-030, rechecked 2026-10-15). The docs now say asset records don't currently include a download URL, and `path` is hidden.
- **Update (2026-10-23, 2026-10-19 spec):** Unchanged: `AssetOutputDto` has no `url`.
- **Update (2026-11-20, staging audit STG-047):** The export guide now downloads asset files through V1 (`GET /api/v1/assets/{asset_id}`, `url`), since V3 has none. Also: do V1 and V3 return the same ID for the same asset, and does the V1 `url` need authentication?
- **Update (2026-11-23, Plytix):** V1 and V3 returned the same ID and file URL for a Dev test asset. V3 returned `url` on Get an asset and Search assets, and a 16-byte range request on it without a token or cookies returned `206` with JPEG bytes. The export guide now downloads through V3, and an overlay adds `url` to `AssetOutputDto` (FB-066). Still open: whether the spec will declare `url`, whether it expires, and whether a product's expanded `assets` include it.
- **Question:** When will `url` be returned, and what does it point to (a permanent file URL, or a signed URL that expires)?

| Plytix response |
| :---- |
| 2026-12-04, December 3 spec: `AssetOutputDto` and `AssetCreateOutputDto` declare `url` ("URL of the asset file"). WriteChoice: the overlay now only describes it. Still open: whether it expires, and whether expanded `assets` on a product include it. |

### GRP-24

- **Observed:** The handoff replaces a group's `attribute_labels` with a related `attributes` list, but `ProductAttributeGroupOutputDto` has no `attributes` property, and the shape isn't defined. The docs no longer show a group's members.
- **Update (2026-10-23, 2026-10-19 spec):** Unchanged: `ProductAttributeGroupOutputDto` still has `attribute_labels` and no `attributes`.
- **Question:** What does `attributes` on a group look like (attribute IDs, or full attribute records), is it a default field or an expansion, and when will the spec declare it?

| Plytix response |
| :---- |
| 2026-12-04, December 3 spec: `attribute_labels` is gone, and `product-attribute-groupings` on the group (`_fields=product-attribute-groupings.*`) lists its attributes with their 1-based `order`. WriteChoice: documented on the group link pages; untested (VERIFY.md). |

### ATTR-29

- **Observed:** The audit doesn't list attribute `status` (declared and returned live) or `formula_attribute_labels`, so their public status is unclear. We still document `status`.
- **Question:** Are attribute `status` and `formula_attribute_labels` public? If `status` stays, can a client see `DELETED`?

| Plytix response |
| :---- |

### FAM-24

- **Observed:** `POST /api/v3/product-families/{product_family_id}/attributes` declares no request body, and neither does the product relationship collection `POST` (the handoff's "incomplete association schemas"). We document the family-attribute body (`attribute_id`, `level`) from live captures through `00-fixes.yaml`.
- **Update (2026-10-23, 2026-10-19 spec):** Half fixed: the product relationship link body is now declared (`ProductRelationshipLinkInputDto`, OAS-10). The family-attribute `POST` still declares no body.
- **Question:** Can the spec declare these request bodies upstream, so we can drop our fixes?

| Plytix response |
| :---- |
| 2026-12-04, December 3 spec: the family link body is declared (`FamilyAttributeLinkInputDto`, optional `level`) on the new link route (LINK-1). WriteChoice: the old fix went with the old route. |

## 2026-10-19 spec

### REL-23

- **Observed:** The 2026-10-19 spec removes the relationships API: `/api/v3/relationships/*`, `/api/v3/related-products`, and every `/api/v3/products/{product_id}/relationships/*` route (23 operations, 11 of them published). It adds `/api/v3/product-relationship-types/*` (search, create, get, update, delete, field routes) and `POST`/`PATCH /api/v3/products/{product_identifier}/product_relationship_types` plus `POST .../product_relationship_types/unlink`. `ProductOutputDto.product_relationships` is replaced by `product_relationships_from` and `product_relationships_to`. We've removed the old pages and keep the 11 new operations `pending`, so the docs currently have no relationships reference. This may also answer REL-2.
- **Update (2026-11-20, staging audit STG-005, NEW-011):** The guides no longer show the retired routes or the `product_relationships` field as usable; they point to V1/V2 for relationships until the new routes are documented. The 33 historical redirects to the removed relationship pages now land on the endpoint mapping's relationship sections.
- **Question:** Which of the 11 new operations are public? Are the old routes gone from production, or only from the spec? Are `product_relationships_from`/`_to` public fields?

| Plytix response |
| :---- |
| 2026-11-09, David (Slack): "The endpoints public in the latest spec should be the one public." WriteChoice: all 11 are to be public. They stay `pending` in `visibility.yaml` until `ops/relationships.yaml` describes them: switching them on fails `api:build` (6 operations with no description, and the `GET .../{path}` 200 renders as `null`). The two follow-ups (old routes in production, `product_relationships_from`/`_to`) are still open. |
| 2026-12-04, December 3 spec: `product_relationships_to` is now "outgoing" and `_from` "incoming" (D4), and the relationship routes are restructured as link routes (REL-24). They stay `pending`. |

### PROD-21

- **Observed:** The 2026-10-19 spec drops the generic `POST /api/v3/products/{identifier}/{path}` link route (and `POST /api/v3/product-families/{identifier}/{path}`) in favor of the dedicated link routes (`POST /api/v3/products/{identifier}/categories`, and so on). Our "Link a record to a product" page is removed; we point readers to the category link route instead.
- **Update (2026-11-20, staging audit STG-006):** "Update and delete records" no longer offers POST on any field path, and lists only the declared link routes. Still open: whether the generic POST answers in production.
- **Question:** Does the generic `POST` still work in production, or is it retired?

| Plytix response |
| :---- |

### LIST-24

- **Observed:** In the 2026-10-19 spec, `AssetListOutputDto.type` allows `AssetList` besides `Smart` and `Static`, while create (`ListCreateType`) accepts only `Smart` and `Static`. We describe only `Smart` and `Static`.
- **Question:** When does a list come back with `type: AssetList`, and what does it mean?

| Plytix response |
| :---- |

### OAS-31

- **Observed:** The 2026-10-19 spec drops `account_id` from every output schema, and adds descriptions to the `PATCH .../{identifier}/{path}` routes saying a JSON object body is merged into the field. We already omitted `account_id`, and our field-route pages document only single-value replacement.
- **Question:** Is the object-merge behavior live for every resource (for example `PATCH /api/v3/products/{id}/attributes` with `{"color": "blue"}`)? Has `account_id` been removed from the responses, or only from the spec?

| Plytix response |
| :---- |

## 2026-10-23 authentication guide

### AUTH-1

- **Observed:** The V3 authentication guide says V3 uses access tokens created in the **API v3** tab of the account settings, that they "work only with API V3", and that no API key and password exchange is required. Our live V3 testing (`config/api-testing.config.md`) authenticated with a JWT from the V1/V2 `POST https://auth.plytix.com/auth/api/get-token` exchange on `pim.dev.plytix.com`, and that JWT's claims carried the account's rate limits. The docs no longer say a V1/V2 token works on V3, or that the token carries the rate limits.
- **Question:** Does V3 still accept a token from the V1/V2 `get-token` exchange, and for how long? Do V3 access tokens carry the account's rate limits the way the V1/V2 JWT does? What does the `403` body look like when a token lacks a permission (for example, a **Read** token sending a `PATCH`)? Who can create a V3 access token: any user, or only Owners and Admins?

| Plytix response |
| :---- |

### AUTH-2

- **Observed (2026-11-12, review of `reference/v3/authentication.mdx`):** The authentication guide (reconfirmed as current on 2026-11-12) lists token permissions for seven resources: Products, Assets, Product categories, Asset categories, Attributes, Product families, and Relationships. The 2026-10-19 spec also has asset lists (`/api/v3/asset-lists`) and product attribute groups (`/api/v3/product-attribute-groups`), and replaces relationships with product relationship types (`/api/v3/product-relationship-types`, `/api/v3/product-relationships`). The docs list the seven resources as written.
- **Question:** Which token permission governs asset lists, product attribute groups, and product relationship types? For example, do asset lists fall under Assets and attribute groups under Attributes? Does "Relationships" in the token UI cover the new product relationship types endpoints?

| Plytix response |
| :---- |

## 2026-11-20 staging audit

Questions raised while fixing Plytix's staging audit of 17 November 2026. Findings already covered above are noted there (OAS-7, ASSET-25, REL-23, PROD-21).

### DEC-1

- **Observed:** The staging audit (STG-004) found on Dev that `PATCH /api/v3/products/{identifier}/attributes/{label}` on a decimal attribute accepts the bare number `34.99` and rejects the string `"34.99"`. Our own live test (FB-020, `config/api-testing.config.md`) found the opposite: the number returned `422` and the string `204`. The docs now follow the audit (bare number).
- **Question:** Was decimal handling changed on purpose? Does production behave like Dev today, and is the same true for the whole-map and partial-map routes?

| Plytix response |
| :---- |
| 2026-11-23, Plytix (Dev retest on a temporary product): `PATCH /api/v3/products/{id}/attributes/price` with the JSON number `34.99` returned `204`, and a follow-up `GET` confirmed it was saved. The string `"34.99"` returned `422` with `Attribute 'price' is a DecimalAttribute: its value must be a number.` Keep the numeric example. WriteChoice: done; the exact message is on Update and delete records, and the ERP guide's FLAG is gone. Production and the map routes weren't covered. |

### MIG-1

- **Observed:** The audit (NEW-006) asked whether the migration map is selective. It now covers all 88 operations in the V1/V2 reference, each with an outcome: a V3 endpoint, a workaround, or "keep on V1/V2". Our calls on `POST /api/v1/product_families/{id}/all_attributes/edit` (system-attribute inheritance stays on V1) and the `/filters/*` endpoints (no V3 equivalent) are inferred from the spec.
- **Question:** What migration scope has Core approved? Should any "keep on V1/V2" row name a V3 equivalent instead, and are any V1/V2 operations out of scope for the guide?

| Plytix response |
| :---- |
| 2026-11-23, Plytix: all three V1 `/filters/*` endpoints returned `200` on Dev; keep them in the mapping for integrations that need to discover fields and operators. Keep `all_attributes/edit` (system-attribute inheritance) on V1 until the V3 version is confirmed. `GET /api/v3/product-attribute-definitions` returned `200` and `/api/v3/product-attributes` returned `404`; update that path in the mapping. WriteChoice: filter rows done. The path change is held (FB-065, ATTR-30): the 2026-10-19 spec and every reference page use `/product-attributes`. |

### EXP-1

- **Observed:** The audit (NEW-009) asked that an export not resume after the account changes. The export script now stores a fingerprint of its settings, but V3 has no documented call that identifies the account a token belongs to (`account_id` was dropped from the 2026-10-19 output schemas, OAS-31), so the script asks the reader for an `EXPORT_LABEL` instead.
- **Question:** Is there, or will there be, a V3 call that returns the token's account (a "who am I" endpoint), so a client can bind its state to the account without asking the user?

| Plytix response |
| :---- |
| 2026-11-23, Plytix: V3 has no way to look up the account behind an access token today. Core is targeting December or January for one. Meanwhile, the export guide can check the expected account before resuming by comparing the SKU and ID of a known product. WriteChoice: done; `EXPORT_LABEL` is replaced by `KNOWN_PRODUCT_ID` and `KNOWN_PRODUCT_SKU`, checked before every run (10 offline tests). The planned endpoint isn't mentioned in the docs. |
| 2026-12-04, December 3 Accounts spec: `GET /api/v3/-/auth-context` returns the caller's user, membership, account, and scopes (D13). WriteChoice: published in the reference (Accounts); linking it from Authentication follows. The export guide's known-product check can stay. |

### ERR-1

- **Observed:** The audit (STG-018) asked for example bodies for the common errors, including `403` and `429`. We have live bodies for `401`, `404`, `409`, and `422`; pages that had none now show an example labelled "illustrative" in those formats. No V3 operation declares `429`, and we have no live `403` body (see AUTH-1).
- **Question:** What do the `403` (missing permission or feature) and `429` (rate limit) bodies look like, and do `429` responses carry `Retry-After`? Can the spec declare `429`?

| Plytix response |
| :---- |
| 2026-11-23, Plytix: `401` without a token returns `{"detail":"Unauthorized"}` on Dev and production. `403`: a token with read access to Assets got `200` on `GET /api/v3/assets/{id}` and `403` on `GET /api/v3/products/{id}` with `{"data": [], "errors": [{"name": "Forbidden", "description": "None of the scopes pim:products:read granted"}]}`. `429`: 24 concurrent reads per version; V1 returned four `429`s with `Retry-After: 10`, V3 returned `200` for all 24, so V3's `429` is still unverified and Plytix will send more. Add the V3 example to OpenAPI once captured. WriteChoice: `401` and `403` examples on Errors and status codes, the `403` description on Authentication, `Retry-After` on V1/V2 Rate limits. Still open: the V3 `429` body and headers, and declaring `429` in the spec. |

### ATTR-30

- **Observed (2026-11-23):** Plytix found on Dev that `GET /api/v3/product-attribute-definitions` returns `200` and `GET /api/v3/product-attributes` returns `404`. The 2026-10-19 spec declares `GET,POST /api/v3/product-attributes` plus its item routes, and has no `product-attribute-definitions`; our live tests used `/product-attributes`. The docs keep the spec path (FB-065).
- **Question:** Has `/api/v3/product-attributes` been renamed to `/api/v3/product-attribute-definitions`, and do the item routes (`/{identifier}`, `/{identifier}/{path}`, `/{identifier}/groups`) move with it? Will production follow, and can you send the spec that declares it?

| Plytix response |
| :---- |
| 2026-12-04, December 3 spec: the routes are `/api/v3/product-attribute-definitions` (8 operations), and the group link moved to `/api/v3/product-attribute-groups/{id}/-/link/product-attribute-groupings/...` (LINK-1). WriteChoice: overlays and reference pages renamed; the hand-written pages follow in the feedback-corrector pass (FB-065). |

## 2026-12-03 spec and supplements (received 2026-12-04)

What changed is in `upstream/CHANGES.md`. David's requests are D1-D19 in `materials/project-references/brief/2026-12-04-david-december-update.md`.

### LINK-1

- **Observed:** The 2026-12-03 spec replaces the dedicated link routes (`POST /products/{identifier}/categories`, `/product-attributes/{identifier}/groups`, the nine `/product-families/{product_family_id}/attributes...` routes, `GET /family-attributes`) with `/<entity>/{id}/-/link/<link-entity>/<key>/{value}`, each with `GET`, `POST`, `PATCH`, and `DELETE`, reachable from both sides. These routes declare only their success code (`201`, `200`, `204`) and FastAPI's default `422` (`HTTPValidationError`, a `detail` list). Their success bodies are the untyped `OperationResponse`. Every V3 error we've captured uses the `data`/`errors` envelope, and the replaced routes returned `404` (link not found), `409` (already linked), and `403` on a family level change without automatic inheritance. `00-fixes.yaml` points the `422` at `OperationResponse` and declares those errors on the 12 published link operations. We publish one side of each pair (product to category, family to attribute, group to attribute) and hold the mirror side as `review`.
- **Question:** What does `data` hold on a link `201`, and on the `200` of GET and PATCH? Is it the link row (`ProductCategorizationRowOutputDto`, `FamilyAttributeOutputDto`, `ProductAttributeGroupingRowOutputDto`)? Which errors do these routes return, with which bodies (unknown ID, not linked, already linked, system attribute)? Can the spec declare them? Should both sides of each link be public, or is one side enough?

| Plytix response |
| :---- |
| 2026-12-07, David (partial): for family-attribute links, Core specifies `201` on create and `200` on read or update, each with the association row in `data`: `product_family_id`, `product_attribute_definition_id`, and `level`. Writes apply asynchronously, so a read right after may lag. Use that example for family-attribute links only. WriteChoice: `ops/family-attributes.yaml` has the three examples and the lag note on PATCH. Still open: the bodies of the product-category and attribute-group links, the error bodies, and whether both sides should be public. |

### REL-24

- **Observed:** David's message (2026-12-04) says the relationship routes haven't changed. The 2026-12-03 spec removes the three `/products/{product_identifier}/product_relationship_types` operations and adds 24 link operations: four orderings from the product (`product_relationship_type_id` with `to_product_id` or `from_product_id`, in either order) and two from the relationship type. The link body takes optional `properties`. They stay `pending`; the docs have no relationships reference yet (REL-23).
- **Question:** Which relationship routes are current, and which should be public? What are `properties`?

| Plytix response |
| :---- |
| 2026-12-07, David: for reads, `product_relationships_to` is outgoing and `product_relationships_from` is incoming. Keep the new write routes and `properties` examples out of the beta draft. WriteChoice: the 24 link operations stay `pending`; the spec's descriptions already match. |

### ATTR-31

- **Observed:** On the link routes, the attribute's path parameter is `{attribute_identifier}`, after the literal segment `product_attribute_definition_id`. The name suggests it may take something other than an ID, such as the attribute's label. We document it as the attribute's ID.
- **Question:** Does `{attribute_identifier}` accept only the attribute's ID, or also its label?

| Plytix response |
| :---- |

### ASSET-26

- **Observed:** In the 2026-12-03 spec, `AssetCreateInputDto` takes `downloaded_from` instead of `url` ("Provide exactly one of `downloaded_from` or `content`"). David's message doesn't mention it, and all our create captures used `url`. The docs now use `downloaded_from`, and the captured `422` message ("Either 'url' or 'content' must be provided") is removed until it's captured again. The spec also declares `url` on `AssetOutputDto` now, which answers part of ASSET-25.
- **Question:** Is `url` still accepted on create, and what does the `422` without either field say now?

| Plytix response |
| :---- |
| 2026-12-07, David: use `downloaded_from` as the request field for importing from a URL, and `url` as a response field. Leave asset-to-category writes out of the beta reference and the migration examples. WriteChoice: already aligned in `ops/assets.yaml`; the asset-to-category rows are removed from Migrating to V3 and Endpoint mapping. Still open: the `422` text without either field. |

### PROD-22

- **Observed:** The 2026-12-03 spec adds `sku` to `ProductUpdateInputDto` ("A SKU already taken in the account comes back from PIM as `409`"), and says `sku` and `gtin` reject `null`. Our earlier captures returned `422` for `sku` in a PATCH body (PROD-13). The docs now say the SKU can be changed, with `409` for a SKU in use.
- **Question:** Can a product's SKU be changed through `PATCH /api/v3/products/{identifier}` in production, and does the same apply to the bulk update?

| Plytix response |
| :---- |

### GRP-25

- **Observed:** The 2026-12-03 spec adds an optional `order` to `ProductAttributeGroupCreateInputDto` ("moves the new group to that display position, clamping out-of-range values; omitting it appends the group last"). GRP-20 (whether `order` can be patched) is still open.
- **Question:** Does `order` on create work as described, and is `order` on PATCH confirmed?

| Plytix response |
| :---- |

### LIST-25

- **Observed:** The 2026-12-03 spec renames `/pim-product-lists` to `/product-lists` (8 operations). The old routes were `removed` in `visibility.yaml` (product lists are internal in the endpoint visibility sheet), so the new ones are `removed` too.
- **Question:** Are product lists still internal?

| Plytix response |
| :---- |

### BULK-1

- **Observed:** The Dev appendix verified the bulk flow on `PATCH /api/v3/-/bulk/products/label` (a field path). Following D14, that route and `DELETE /api/v3/-/bulk/products/{path}` are held as `review`, so the reference and the bulk guide document the whole-product `PATCH /api/v3/-/bulk/products` with `{"id", "patch": {...}}` items. That route isn't tested, and the appendix's unknown-SKU `422` was observed on the field-path route.
- **Question:** Does the whole-product bulk update behave the same (`202`, a job, an unknown SKU returns `422` with no job)? Should the field-path bulk routes be public, since they're the verified ones?

| Plytix response |
| :---- |
| 2026-12-07, David: the whole-product `PATCH /api/v3/-/bulk/products` returned `202` with `data.bulk_job_id`; one job finished in `success` with one update and one failure, so read `data.data.summary`. WriteChoice: the guide and reference keep the whole-product route; the field-path routes stay `review`. |

### BULK-2

- **Observed:** `ProcessState` has 15 values. Plytix's partial-failure example names `success`, `failed`, and `cancelled` as end states, and says a running job has no `summary`. The docs tell readers to check the job until it reaches one of those three. No interval is given.
- **Question:** Which states are final (is `skipped` one)? How often should a client check a job, and does each check count against a rate limit? What does the `webhook` call send, and when?

| Plytix response |
| :---- |

### BULK-3

- **Observed:** The `422` body for a batch with an unknown SKU isn't captured. `data.summary` is an untyped object; its keys (`succeeded`, `failed`, `unchanged`, `cancelled`) come from the partial-failure example. The log cap's value isn't given.
- **Question:** Can you send the `422` body, declare the `summary` keys in the spec, and give the log cap?

| Plytix response |
| :---- |
| 2026-12-07, David (partial): the unknown-SKU `422` body is `{"data":[],"errors":[{"name":"NotFoundError","description":"data[1]: product 'DOCS-QA-UNKNOWN-SKU' not found"}]}`; no job was created and the other product was unchanged. Reusing an `external_reference` returned `409` `AlreadyExists` without a new job ID. Embedded logs need repeated `_fields` (`?_fields=id&_fields=state&_fields=data&_fields=logs.*`); a comma-separated list returned `400`; a Products-only token worked. WriteChoice: the `422` example (SKU changed to `GF-Basket-XXL`) and the `409` (declared in `00-fixes.yaml`, description in `ops/bulk.yaml`) are on the PATCH; the page shows the `422`, since `responses.mjs` keeps one error per page. Still open: the `summary` keys in the spec, the log cap, and whether create and delete also return `409`. |

### BULK-4

- **Observed:** `BulkPatchBody` and `BulkDeleteBody` say a query-string filter can select the products instead of `data` ("When omitted, the query-string filter selects them"), but no query parameter is declared on the bulk routes. The docs document only `data`.
- **Question:** Is filter-based bulk update and delete public? What happens on `DELETE /api/v3/-/bulk/products` with no `data` and no filter?

| Plytix response |
| :---- |

### BULK-5

- **Observed:** The Bulk Jobs spec adds job search (`GET /api/v3/-/bulk/-/jobs`) and cancel (`POST /api/v3/-/{action}/-/jobs/{job_id}/cancel`). They're `pending`. The partial-failure example also mentions `GET /api/v3/-/bulk/-/jobs/{id}/logs`, which is the held `/{path}` route.
- **Question:** Should job search and cancel be public?

| Plytix response |
| :---- |
| 2026-12-07, David: keep job lookup in the beta guide and leave job search and cancellation out. WriteChoice: both stay `pending`. |

### ACCT-1

- **Observed:** The Accounts spec is a separate service export with `servers: [{url: "/api/v3"}]`. We publish its routes under `/api/v3` on the PIM host (`https://pim.plytix.com`), like the rest of V3.
- **Question:** Do `/api/v3/-/auth-context`, `/api/v3/users`, and `/api/v3/memberships` answer on `https://pim.plytix.com`? What does a `401` look like there?

| Plytix response |
| :---- |
| 2026-12-07, David: use relative paths in the staged Accounts reference rather than the PIM hostname. WriteChoice: the five Accounts operations set `servers` to `/` in `ops/accounts.yaml`, and the STG-002 patch renders that as a bare path in the code samples. The host and the `401` body are still unconfirmed. |

### ACCT-2

- **Observed:** The Access Model says users and memberships are for "account managers only", and its example manager has `role: ADMIN`. The roles aren't listed.
- **Question:** Which membership roles count as account managers, and what are the possible `role` values?

| Plytix response |
| :---- |

### ACCT-3

- **Observed:** An account manager's credential holds `admin:users:read` and `admin:memberships:read` (Access Model). The **API v3** token settings in our docs list resources such as products and assets with **None**, **Read**, or **Write**.
- **Question:** Do the admin scopes appear in the token permission settings, and under which name? Does a **Full access** token created by an account manager include them?

| Plytix response |
| :---- |
| 2026-12-07, David (partial): the token form groups the admin scopes under **Users and memberships** > **Read**. Users and memberships are read-only and restricted to account managers. Keep auth-context distinct from the admin endpoints: it accepts any valid token without an additional scope. WriteChoice: Authentication and the four users and memberships operations name the setting. Still open: whether a **Full access** token includes it, and which roles count as account managers (ACCT-2). |

### ACCT-4

- **Observed:** `GET /api/v3/-/auth-context` declares only `200`, so Redocly's `operation-4xx-response` rule fails. Like every V3 operation it needs a valid token, so `00-fixes.yaml` declares the `401` that every operation returns.
- **Question:** Can the spec declare the `401`?

| Plytix response |
| :---- |
