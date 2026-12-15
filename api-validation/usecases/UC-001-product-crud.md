# UC-001: Create, update and delete a product

Requested by: Marcos · Approved by: Marcos, 2026-12-15 · Guide target: new guide: product basics

## Goal
Create a product, read it back, change it and delete it.

## Preconditions
Dev PAT works. Nothing else: the flow creates its own product (SKU with a `wc-test-` prefix) and deletes it at the end.

## Steps
1. Create a product with a SKU and a label (`POST /products`)
2. Read it back by its id (`GET /products/{identifier}`)
3. Update the label and the status (`PATCH /products/{identifier}`)
4. Read one field of it (`GET /products/{identifier}/{path}`, for example `label`)
5. Delete the product (`DELETE /products/{identifier}`); a read afterwards returns not found
6. Can a product be read by its SKU instead of its id? (question: an earlier test said no; the flow checks the live answer)

## Expected end state
The product exists after step 1, shows the new label after step 3, and is gone after step 5. No test product is left behind.

## Variations worth checking
Duplicate SKU on create. Delete a product that does not exist. `DELETE /products/{identifier}/{path}` is NOT part of this flow: an earlier test showed it deleting the whole product, so it is tested in the PROD endpoint session on a throwaway product only.
