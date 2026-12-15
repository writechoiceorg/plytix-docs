# UC-005: Upload an asset and organise it

Requested by: Marcos · Approved by: Marcos, 2026-12-15 · Guide target: new guide: assets

## Goal
Add an asset from a URL, put it in a category, and group assets in a list.

## Preconditions
A public image URL the API can download. The flow creates a category and a list.

## Steps
1. Create an asset category (`POST /asset-categories`)
2. Create an asset from a URL (`POST /assets`, with `downloaded_from`)
3. Put the asset in the category (question: the category POST route is out of scope; earlier tests set `category_ids` with a PATCH, but the spec's PATCH lists only `filename` and `alt_text`; the flow finds the working way)
4. Update the alt text (`PATCH /assets/{identifier}`)
5. Create an asset list (`POST /asset-lists`)
6. Read the asset, the category and the list (`GET /assets/{identifier}`, `GET /asset-categories/{identifier}`, `GET /asset-lists/{identifier}`)
7. Delete the asset, the list and the category (`DELETE` on each)

## Expected end state
The asset exists with the alt text; it shows in the category if a working way is found; everything is deleted at the end.

## Variations worth checking
Create with neither `downloaded_from` nor `content` (earlier tests: a cross-field rule). A URL that is not reachable.
