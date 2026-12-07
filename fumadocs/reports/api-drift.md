# V3 spec build report

Source: `upstream/openapi-v3.json` · Result: **PASS**

Visibility: 85 public operations published; excluded 40 pending, 17 review, 1 on-hold, 8 removed, 43 internal; 0 unclassified. Pruned 170 unreachable components.

Coverage: 85/85 operations edited, 85/85 described, 85/85 clean operationIds, 168/168 params described, 127/151 responses with examples. Details: `reports/api-coverage.md`.

## Supplements

### product-bulks (`upstream/supplements/product-bulks.json`, sha256 92895ee336b0)

Product Bulk spec from David (2026-12-04, chat attachment): types the 202 of the bulk product operations (data.bulk_job_id), which the 2026-12-03 baseline declares with an empty schema.

- Operations added: none
- Operations replacing the baseline's: `POST /api/v3/-/bulk/products`, `DELETE /api/v3/-/bulk/products`, `PATCH /api/v3/-/bulk/products`, `DELETE /api/v3/-/bulk/products/{path}`, `PATCH /api/v3/-/bulk/products/{path}`
- Baseline operations kept over the supplement's: none
- Same contract as the baseline (remove from the supplement): none
- Components added: 2; identical to the baseline's: 14; differing only in wording (baseline's kept): none; renamed: none

### bulk-jobs (`upstream/supplements/bulk-jobs.json`, sha256 92ade153083b)

Bulk Jobs spec from David (2026-12-04, chat attachment): the job lookup (GET /api/v3/-/bulk/-/jobs/{identifier}), job search and cancel, which the baseline doesn't have.

- Operations added: `POST /api/v3/-/{action}/-/jobs/{job_id}/cancel`, `GET /api/v3/-/bulk/-/jobs`, `GET /api/v3/-/bulk/-/jobs/{identifier}`, `GET /api/v3/-/bulk/-/jobs/{identifier}/{path}`
- Operations replacing the baseline's: none
- Baseline operations kept over the supplement's: none
- Same contract as the baseline (remove from the supplement): none
- Components added: 9; identical to the baseline's: 6; differing only in wording (baseline's kept): none; renamed: none

### backend-accounts-v3 (`upstream/supplements/backend-accounts-v3.json`, sha256 c1dd75db3271)

Accounts spec from David (2026-12-04, chat attachment): who am I (GET /api/v3/-/auth-context) and the users and memberships list and get, for account managers. Extends the baseline; it doesn't replace it.

- Operations added: `GET /api/v3/-/auth-context`, `GET /api/v3/memberships`, `GET /api/v3/memberships/{identifier}`, `GET /api/v3/memberships/{identifier}/{path}`, `GET /api/v3/users`, `GET /api/v3/users/{identifier}`, `GET /api/v3/users/{identifier}/{path}`
- Operations replacing the baseline's: none
- Baseline operations kept over the supplement's: none
- Same contract as the baseline (remove from the supplement): none
- Components added: 14; identical to the baseline's: 3; differing only in wording (baseline's kept): none; renamed: none

### Held for review (17)

Marked `review` in visibility.yaml: not published until Plytix decides.

- `GET /api/v3/product-categories/{product_category_id}/-/link/product-categorizations/product_id/{product_identifier}`
- `POST /api/v3/product-categories/{product_category_id}/-/link/product-categorizations/product_id/{product_identifier}`
- `DELETE /api/v3/product-categories/{product_category_id}/-/link/product-categorizations/product_id/{product_identifier}`
- `PATCH /api/v3/product-categories/{product_category_id}/-/link/product-categorizations/product_id/{product_identifier}`
- `GET /api/v3/product-attribute-definitions/{attribute_identifier}/-/link/product-family-attributes/product_family_id/{product_family_id}`
- `POST /api/v3/product-attribute-definitions/{attribute_identifier}/-/link/product-family-attributes/product_family_id/{product_family_id}`
- `DELETE /api/v3/product-attribute-definitions/{attribute_identifier}/-/link/product-family-attributes/product_family_id/{product_family_id}`
- `PATCH /api/v3/product-attribute-definitions/{attribute_identifier}/-/link/product-family-attributes/product_family_id/{product_family_id}`
- `GET /api/v3/product-attribute-definitions/{attribute_identifier}/-/link/product-attribute-groupings/product_attribute_group_id/{product_attribute_group_id}`
- `POST /api/v3/product-attribute-definitions/{attribute_identifier}/-/link/product-attribute-groupings/product_attribute_group_id/{product_attribute_group_id}`
- `DELETE /api/v3/product-attribute-definitions/{attribute_identifier}/-/link/product-attribute-groupings/product_attribute_group_id/{product_attribute_group_id}`
- `PATCH /api/v3/product-attribute-definitions/{attribute_identifier}/-/link/product-attribute-groupings/product_attribute_group_id/{product_attribute_group_id}`
- `DELETE /api/v3/-/bulk/products/{path}`
- `PATCH /api/v3/-/bulk/products/{path}`
- `GET /api/v3/-/bulk/-/jobs/{identifier}/{path}`
- `GET /api/v3/memberships/{identifier}/{path}`
- `GET /api/v3/users/{identifier}/{path}`

## Warnings (159)

- lint: info-license: Info object should contain `license` field. (#/info)
- lint: tag-description: Tag object should contain `description` field. (#/tags/0/description)
- lint: tag-description: Tag object should contain `description` field. (#/tags/1/description)
- lint: tag-description: Tag object should contain `description` field. (#/tags/2/description)
- lint: tag-description: Tag object should contain `description` field. (#/tags/3/description)
- lint: tag-description: Tag object should contain `description` field. (#/tags/4/description)
- lint: tag-description: Tag object should contain `description` field. (#/tags/5/description)
- lint: tag-description: Tag object should contain `description` field. (#/tags/6/description)
- lint: tag-description: Tag object should contain `description` field. (#/tags/7/description)
- lint: tag-description: Tag object should contain `description` field. (#/tags/8/description)
- lint: tag-description: Tag object should contain `description` field. (#/tags/9/description)
- lint: tag-description: Tag object should contain `description` field. (#/tags/10/description)
- lint: tag-description: Tag object should contain `description` field. (#/tags/11/description)
- lint: tag-description: Tag object should contain `description` field. (#/tags/12/description)
- lint: tag-description: Tag object should contain `description` field. (#/tags/13/description)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `created` property must match format "date-time". (#/paths/~1api~1v3~1products/get/responses/200/content/application~1json/examples/filtered/value/data/0/created)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `created` property type must be null. (#/paths/~1api~1v3~1products/get/responses/200/content/application~1json/examples/filtered/value/data/0/created)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `created` property must match a schema in anyOf. (#/paths/~1api~1v3~1products/get/responses/200/content/application~1json/examples/filtered/value/data/0/created)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `created` property must match format "date-time". (#/paths/~1api~1v3~1products/get/responses/200/content/application~1json/examples/filtered/value/data/1/created)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `created` property type must be null. (#/paths/~1api~1v3~1products/get/responses/200/content/application~1json/examples/filtered/value/data/1/created)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `created` property must match a schema in anyOf. (#/paths/~1api~1v3~1products/get/responses/200/content/application~1json/examples/filtered/value/data/1/created)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `created` property must match format "date-time". (#/paths/~1api~1v3~1assets/get/responses/200/content/application~1json/examples/firstPage/value/data/0/created)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `created` property type must be null. (#/paths/~1api~1v3~1assets/get/responses/200/content/application~1json/examples/firstPage/value/data/0/created)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `created` property must match a schema in anyOf. (#/paths/~1api~1v3~1assets/get/responses/200/content/application~1json/examples/firstPage/value/data/0/created)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `modified` property must match format "date-time". (#/paths/~1api~1v3~1assets/get/responses/200/content/application~1json/examples/firstPage/value/data/0/modified)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `modified` property type must be null. (#/paths/~1api~1v3~1assets/get/responses/200/content/application~1json/examples/firstPage/value/data/0/modified)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `modified` property must match a schema in anyOf. (#/paths/~1api~1v3~1assets/get/responses/200/content/application~1json/examples/firstPage/value/data/0/modified)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `created` property must match format "date-time". (#/paths/~1api~1v3~1assets/get/responses/200/content/application~1json/examples/firstPage/value/data/1/created)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `created` property type must be null. (#/paths/~1api~1v3~1assets/get/responses/200/content/application~1json/examples/firstPage/value/data/1/created)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `created` property must match a schema in anyOf. (#/paths/~1api~1v3~1assets/get/responses/200/content/application~1json/examples/firstPage/value/data/1/created)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `modified` property must match format "date-time". (#/paths/~1api~1v3~1assets/get/responses/200/content/application~1json/examples/firstPage/value/data/1/modified)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `modified` property type must be null. (#/paths/~1api~1v3~1assets/get/responses/200/content/application~1json/examples/firstPage/value/data/1/modified)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `modified` property must match a schema in anyOf. (#/paths/~1api~1v3~1assets/get/responses/200/content/application~1json/examples/firstPage/value/data/1/modified)
- lint: no-illogical-composition-keywords: Schemas in `oneOf` must be mutually exclusive. Found overlapping schemas: `From a URL` and `From file content`. Add `downloaded_from`, `content` to `required` in every schema; an optional property cannot distinguish the schemas. (#/components/schemas/AssetCreateInputDto/oneOf)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `created` property must match format "date-time". (#/paths/~1api~1v3~1assets~1{identifier}/get/responses/200/content/application~1json/examples/asset/value/data/created)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `created` property type must be null. (#/paths/~1api~1v3~1assets~1{identifier}/get/responses/200/content/application~1json/examples/asset/value/data/created)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `created` property must match a schema in anyOf. (#/paths/~1api~1v3~1assets~1{identifier}/get/responses/200/content/application~1json/examples/asset/value/data/created)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `modified` property must match format "date-time". (#/paths/~1api~1v3~1assets~1{identifier}/get/responses/200/content/application~1json/examples/asset/value/data/modified)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `modified` property type must be null. (#/paths/~1api~1v3~1assets~1{identifier}/get/responses/200/content/application~1json/examples/asset/value/data/modified)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `modified` property must match a schema in anyOf. (#/paths/~1api~1v3~1assets~1{identifier}/get/responses/200/content/application~1json/examples/asset/value/data/modified)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `created` property must match format "date-time". (#/paths/~1api~1v3~1product-categories/get/responses/200/content/application~1json/examples/firstPage/value/data/0/created)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `created` property type must be null. (#/paths/~1api~1v3~1product-categories/get/responses/200/content/application~1json/examples/firstPage/value/data/0/created)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `created` property must match a schema in anyOf. (#/paths/~1api~1v3~1product-categories/get/responses/200/content/application~1json/examples/firstPage/value/data/0/created)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `modified` property must match format "date-time". (#/paths/~1api~1v3~1product-categories/get/responses/200/content/application~1json/examples/firstPage/value/data/0/modified)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `modified` property type must be null. (#/paths/~1api~1v3~1product-categories/get/responses/200/content/application~1json/examples/firstPage/value/data/0/modified)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `modified` property must match a schema in anyOf. (#/paths/~1api~1v3~1product-categories/get/responses/200/content/application~1json/examples/firstPage/value/data/0/modified)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `created` property must match format "date-time". (#/paths/~1api~1v3~1product-categories/get/responses/200/content/application~1json/examples/firstPage/value/data/1/created)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `created` property type must be null. (#/paths/~1api~1v3~1product-categories/get/responses/200/content/application~1json/examples/firstPage/value/data/1/created)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `created` property must match a schema in anyOf. (#/paths/~1api~1v3~1product-categories/get/responses/200/content/application~1json/examples/firstPage/value/data/1/created)
- lint: no-invalid-media-type-examples: Example value must conform to the schema: `modified` property must match format "date-time". (#/paths/~1api~1v3~1product-categories/get/responses/200/content/application~1json/examples/firstPage/value/data/1/modified)
- …and 109 more

## Notices (1)

- on hold: 1 operations left out (2 overlay edits kept, not applied): GET /api/v3/product-relationships
