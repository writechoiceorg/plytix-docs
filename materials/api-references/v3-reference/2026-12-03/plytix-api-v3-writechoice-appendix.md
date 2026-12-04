# API v3 beta: examples verified in Dev

A short appendix for the WriteChoice documentation update. The examples below use placeholders and trimmed responses. They describe the API behavior observed in Dev on December 3, 2026. Recheck them against the beta build before publishing.

## Update a product

| Operation | Example request body | Observed result |
| --- | --- | --- |
| `PATCH /api/v3/products/{id}` | `{"label":"Updated label"}` | `200 OK`; the updated product is in `data`. |
| `PATCH /api/v3/products/{id}/label` | `"Updated field value"` | `200 OK`; `data` contains the product, not just the label. |

The examples were verified with a GET by ID and by SKU. The change did not alter the test product's ID, SKU, status or unrelated text attribute. Do not copy the old `204 No Content` examples for these two PATCH operations.

## Follow a product relationship

For a link **A → B**, the product A response shows the edge in `product_relationships_to` (outgoing). The product B response shows it in `product_relationships_from` (incoming). Both identify A as `from_product_id` and B as `to_product_id`.

## Read and restore an inherited value

For a test variant with an inherited text field:

| Step | Value on the variant | Where the API reports the source |
| --- | --- | --- |
| Read before an override | `"Text parent"` | `data.attribute_sources.inherited` contains `attributes.test_text`. |
| PATCH the variant's `attributes/test_text` path to `"Text override"` | `"Text override"` | `data.attribute_sources.overwritten` contains `attributes.test_text`. |
| DELETE the same **field path**, then read the variant again | `"Text parent"` | `data.attribute_sources.inherited` contains `attributes.test_text` again. The DELETE returned `204`. |

For family–attribute link examples, use the new `product_attribute_definition_id` path segment. A follow-up GET did not always reflect a link addition or deletion immediately in Dev. Verify the change with a later read rather than repeating the write immediately.

## Write and read media attributes

Use the field path `/api/v3/products/{id}/attributes/{label}`.

| Type | PATCH body | Response from GET of that field |
| --- | --- | --- |
| Single media | `"ASSET_A"` | `{"data":["ASSET_A"],"errors":[]}` |
| Media gallery | `["ASSET_A","ASSET_B"]` | `{"data":["ASSET_A","ASSET_B"],"errors":[]}` |

The gallery kept its input order. The attribute read returns IDs; the asset detail response includes `url`. These examples do not establish support for passing a URL or object as the attribute value.

## Submit a bulk product update and check the outcome

`PATCH /api/v3/-/bulk/products/label`

```json
{"data":[{"id":"SKU_A","patch":"New label A"},{"id":"SKU_B","patch":"New label B"}]}
```

`202 Accepted` means the request was accepted for processing, not that the products were updated. The observed response was:

```json
{"data":{"bulk_job_id":"JOB_ID"},"errors":[]}
```

Use that ID in `GET /api/v3/-/bulk/-/jobs/{id}`. Inspect `data.state` **and** `data.data.summary`. In a separate Dev run, deliberately updating two test products with one conflicting SKU produced a job that finished with the following result:

```json
{"data":{"state":"success","data":{"summary":{"succeeded":1,"failed":1,"unchanged":0,"cancelled":0}}}}
```

Do not infer that every product succeeded from the job state alone. By contrast, a request with an unknown SKU returned `422` with no job ID and did not update the other product. The December 3 OpenAPI does not yet include the job lookup or a typed `202` response, so confirm those reference details with Core before publishing.
