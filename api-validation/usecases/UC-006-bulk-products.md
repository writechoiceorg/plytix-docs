# UC-006: Update many products in one request and follow the job

Requested by: Marcos · Approved by: Marcos, 2026-12-15 · Guide target: new guide: bulk operations

## Goal
Send one request that changes several products and check how it finished.

## Preconditions
Two or three products created by the flow. The Dev account must allow bulk requests (bulk is described as limited to large clients: if refused, the flow is blocked).

## Steps
1. Create three products (`POST /products`)
2. Send a bulk update for all three (`PATCH /-/bulk/products`, with `data`); the response is a 202 with a job id
3. Follow the job until it finishes (`GET /-/bulk/-/jobs/{identifier}`)
4. Read the three products to confirm the change (`GET /products/{identifier}`)
5. Send a bulk create for two new products and a bulk delete for them (`POST /-/bulk/products`, `DELETE /-/bulk/products`), following each job the same way
6. Delete the products left over (`DELETE /products/{identifier}`)
7. How long does a job take, and what does a failed item look like? (question: answered by the run)

## Expected end state
The job reaches a finished state; the three products show the new values; no test product remains.

## Variations worth checking
A bulk request with one invalid item. An `external_reference` on the request. A `webhook` is not part of this flow (polling only).
