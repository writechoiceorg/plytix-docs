# UC-002: Find products with filters, fields and pages

Requested by: Marcos · Approved by: Marcos, 2026-12-15 · Guide target: new guide: search products

## Goal
Find products by SKU or attribute, choose which fields come back, and page through the results.

## Preconditions
The account holds products (it does: SKUs like `BAG-10157`). The flow reads only; it creates nothing.

## Steps
1. List products with only some fields (`GET /products` with `_fields`)
2. Page through the list (`GET /products` with `_page` and `_page_size`), following the next page
3. Filter by SKU (`GET /products` with a filter on `sku`)
4. Sort the list (`GET /products` with `_sort_by`)
5. Open one product from the results (`GET /products/{identifier}`)
6. Which filter syntax does the live API accept? (question: earlier tests found the query-string form; the spec declares no query parameters)

## Expected end state
Each page has at most the requested size; the second page differs from the first; the filter returns only matching SKUs; the requested fields are the only ones present.

## Variations worth checking
Unknown field in `_fields`. Page size 0 or above the maximum. A filter that matches nothing.
