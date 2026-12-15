# UC-003: Organise products with categories

Requested by: Marcos · Approved by: Marcos, 2026-12-15 · Guide target: new guide: categories

## Goal
Put a product into a category and take it out again.

## Preconditions
A product and a category, both created by the flow.

## Steps
1. Create a category (`POST /product-categories`)
2. Create a product (`POST /products`)
3. Link the product to the category (`POST /products/{product_identifier}/-/link/product-categorizations/product_category_id/{product_category_id}`)
4. Check the link (`GET` on the same route)
5. Read the category and the product to see the link from both sides (`GET /product-categories/{identifier}`, `GET /products/{identifier}`)
6. Unlink (`DELETE` on the link route), then delete the product and the category (`DELETE /products/{identifier}`, `DELETE /product-categories/{identifier}`)
7. What does `PATCH` on the link route change? (question: the spec declares it, the body is not described)

## Expected end state
After linking, the product shows the category; after unlinking it does not; both records are deleted at the end.

## Variations worth checking
A child category (`parent_id`). Linking twice. Linking a category that does not exist.
