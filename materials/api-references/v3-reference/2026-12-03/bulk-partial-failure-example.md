# Bulk with a partial failure

Illustrative example built from the code and the schemas in this folder, not captured from a run. A products bulk
update where one product is changed, one already had the value and one fails. The other products are processed
anyway.

## 1. Start the bulk

`PATCH /api/v3/-/bulk/products/label` (schema: `product-bulks.openapi.json`)

```json
{
  "data": [
    { "id": "SKU-1", "patch": "New label" },
    { "id": "SKU-2", "patch": "New label" },
    { "id": "SKU-3", "patch": "New label" }
  ],
  "external_reference": "relabel-2026-12-04"
}
```

`202 Accepted` (`BulkJobAcceptedResponse`):

```json
{ "data": { "bulk_job_id": "6751a0c4f1d2b3a4c5d6e7f8" } }
```

## 2. Read the job with its logs

`GET /api/v3/-/bulk/-/jobs/6751a0c4f1d2b3a4c5d6e7f8?_fields=id,state,external_reference,created,modified,data,logs.*`
(schema: `bulk-jobs.openapi.json`)

`logs` is only present when it is selected in `_fields`; `logs.*` selects all its fields.

`200 OK`:

```json
{
  "data": {
    "id": "6751a0c4f1d2b3a4c5d6e7f8",
    "state": "success",
    "external_reference": "relabel-2026-12-04",
    "created": "2026-12-04T09:50:01.120000",
    "modified": "2026-12-04T09:50:03.870000",
    "data": {
      "operation": "update",
      "entity": "products",
      "summary": { "succeeded": 1, "unchanged": 1, "failed": 1, "cancelled": 0 }
    },
    "logs": [
      {
        "id": "6751a0c8e4b0a1b2c3d4e5f6",
        "resource_id": "6751a0b1c2d3e4f5a6b7c8d9",
        "resource_result": "error",
        "data": {
          "id": "6751a0b1c2d3e4f5a6b7c8d9",
          "sku": "SKU-3",
          "errors": "Value is not valid for the attribute label"
        },
        "created": "2026-12-04T09:50:03.500000"
      }
    ]
  }
}
```

## How to read it

- The job ends in `state: "success"` even when some items fail. It is `failed` only when PIM could not attach the
  results to the job at all. Clients must read `data.summary.failed`, not `state`.
- `summary` counts the items of each outcome: `succeeded` (changed), `unchanged` (already had the value), `failed`
  and `cancelled`. `unchanged` is only counted by the v3 bulks.
- Only failed items are logged, one log per item with `resource_result: "error"`, the product in `resource_id` and
  PIM's error in `data`. The number of logs is capped, so `summary.failed` can be higher than the number of logs.
- The logs are also readable on their own at `GET /api/v3/-/bulk/-/jobs/{id}/logs`, and can be filtered when
  searching jobs, e.g. `logs.resource_result[eq]=error`.
- A job still running has no `summary` yet. A cancelled one (`POST /api/v3/-/bulk/-/jobs/{id}/cancel`, answers
  `CancelJobResponse`) ends as `cancelled`; a cancel that cannot apply answers `409`.

## Gaps in the schemas

- `data.summary` is an untyped object (`additionalProperties: true`): its keys are described above only.
- `GET /api/v3/-/bulk/-/jobs/{identifier}/{path}` has an untyped 200.
