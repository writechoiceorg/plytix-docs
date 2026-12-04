# David's December update (API V3 beta and MCP close-out)

Three messages from David (Plytix), received 2026-12-03/04 and shared by the user on 2026-12-04. The attachments are saved in `materials/api-references/v3-reference/2026-12-03/`; the December 3 OpenAPI is on Google Drive as `openapi_pimv3_20261203 (Latest spec).json`.

The messages are verbatim below. The numbered item list after them is WriteChoice's split into atomic items (D1, D2, ...) for `feedback-corrector` runs and `feedback-flags.md`; it isn't part of David's text.

---

## Message 1

> Hi @Marcos,
>
> Following up on our December plan, I’d like to focus the remaining work on closing out the MCP beta docs and getting the API v3 docs ready for beta.
>
> 1. Refresh the API v3 reference, guides and migration examples.
> Please use the December 3 OpenAPI as the baseline (https://drive.google.com/file/d/1PnCuaHtzpbKJTypAbL68hSjK5kCdWZpW/view?usp=drive_link).
>
> • Update the affected PATCH examples, including updates to individual fields, from 204 No Content to 200 OK with the updated resource in data..
> • Update the family-attribute routes and examples to use product_attribute_definition_id instead of attribute_id where the spec changed. Also check the migration examples for fields no longer in the spec, such as file_size and content_type on assets, and path, slug and n_children on product categories..
> • The product relationship routes haven’t changed, but the spec reverses the descriptions for incoming and outgoing relationships. .
> • The new spec includes attribute_sources. Please don't carry over the existing quotas or assume each request counts as one..
>
> 2. Add a practical Bulk guide.
> Bulk is in scope for both the API v3 and MCP betas, but the workflows should be documented separately. For API v3, show how to submit a product batch, read data.bulk_job_id from the 202 Accepted response, and check GET /api/v3/-/bulk/-/jobs/{id}. I verified create, update and delete in Dev. One update job returned state: "success" even though one product failed and another was updated, so the example should show how to check the counts in data.data.summary. A request with an unknown SKU returned 422 without creating a job or changing the other product. The current OpenAPI doesn’t include the job lookup or a typed 202 response.
>
> 3. Close out the MCP docs.
> Please let me know when the current MCP changes are on main and which commit I should deploy. Keep Copilot Studio separate from Microsoft 365 Copilot Chat: the Studio steps don’t apply to Copilot Chat, and Core is checking whether we can support the custom federated connector’s OAuth requirements. Please also prepare a short note on changelog history: the product’s Versions tab shows the Plytix user and the MCP client used, such as “via Claude,” not the specific AI model. This is available in Dev and planned for production on December 14, so please hold that note until the rollout is confirmed.
>
> The goal is to have the API v3 docs ready for the beta by Monday, December 21. Please keep them staged until we confirm the rollout. Could you let me know what you can close by then and what you still need from us?
> Thanks for all the work on this.

## Message 2

> one follow-up to my previous message: I'm attaching a short appendix with API v3 request and response examples verified in Dev. You can use these when updating the reference and migration guide, and flag anything that differs when you test against the beta build. Thanks! [ATTACHMENT 1]

Attachment 1: `materials/api-references/v3-reference/2026-12-03/plytix-api-v3-writechoice-appendix.md`

## Message 3

> Quick follow-up to the API v3 appendix: Sharing the updated Product Bulk and Bulk Jobs OpenAPI files, plus an illustrative partial-failure example. Please use these alongside the December 3 baseline to type the 202 Accepted response (data.bulk_job_id) and add GET /api/v3/-/bulk/-/jobs/{identifier} to the reference.
>
> In the guide, please show that a job can finish with state: "success" even when individual items fail. Use data.data.summary to explain the outcome, and keep the 422 rejection before job creation as a separate example.
>
> The last addition: Sharing the Accounts OpenAPI and an access model with examples. Please use the attached JSON to extend the December 3 baseline, not replace it, and use the HTML as a source for the permissions and examples.
>
> • Users and memberships: Please document the read-only list and lookup endpoints for the current account. They’re restricted to account managers; other authenticated callers receive 403 Forbidden..
> • Who am I: Please add GET /api/v3/-/auth-context to the reference and link to it from the authentication guide. Any authenticated caller can use it without an additional scope. It returns the caller’s user, membership, account, and the scopes granted to their credential. Please include a short request and response example so developers can check which account and scopes they’re working with..
>
> Please flag the generic /{path} routes in the export for review rather than publishing them as separate endpoints for now.
>
> That should be all but feel free to let me know if there is any question.

Attachments, all in `materials/api-references/v3-reference/2026-12-03/`:

- `product-bulks.openapi.json` (Product Bulk OpenAPI)
- `bulk-jobs.openapi.json` (Bulk Jobs / Process Manager OpenAPI)
- `bulk-partial-failure-example.md` (illustrative, not captured from a run)
- `backend-accounts-v3.openapi.json` (Accounts OpenAPI)
- `API v3 Access Model.html` (permissions and examples; its sample people and company are placeholders)

---

## Items (WriteChoice split)

| # | Type | Item | Source |
|---|---|---|---|
| D1 | Factual | Use the December 3 OpenAPI as the baseline for the V3 reference, guides and migration examples. | Msg 1, §1 |
| D2 | Factual | PATCH, including updates to individual fields, returns `200 OK` with the updated resource in `data`, not `204 No Content`. Update the affected examples. | Msg 1, §1; appendix "Update a product" |
| D3 | Factual | Family-attribute routes and examples use `product_attribute_definition_id` instead of `attribute_id` where the spec changed. | Msg 1, §1; appendix |
| D4 | Factual | Check the migration examples for fields no longer in the spec: `file_size` and `content_type` on assets; `path`, `slug` and `n_children` on product categories. | Msg 1, §1 |
| D5 | Factual | Product relationship routes are unchanged, but the spec reverses the incoming/outgoing descriptions: `product_relationships_to` is outgoing, `product_relationships_from` is incoming. | Msg 1, §1; appendix "Follow a product relationship" |
| D6 | Factual | The new spec includes `attribute_sources` (`inherited`, `overwritten`); deleting a variant's field path restores the inherited value. | Msg 1, §1; appendix "Read and restore an inherited value" |
| D7 | Factual | Don't carry over the existing quotas, and don't assume each request counts as one. | Msg 1, §1 |
| D8 | Scope | Add a practical V3 Bulk guide: submit a product batch, read `data.bulk_job_id` from the `202 Accepted`, check `GET /api/v3/-/bulk/-/jobs/{id}`. Document the API V3 and MCP bulk workflows separately. | Msg 1, §2; Msg 3 |
| D9 | Factual | A job can end with `state: "success"` while items failed; show how to read `data.data.summary`. | Msg 1, §2; Msg 3; appendix |
| D10 | Factual | An unknown SKU returns `422` with no job and doesn't change the other product. Keep it as a separate example. | Msg 1, §2; Msg 3; appendix |
| D11 | Scope | Type the `202 Accepted` (`data.bulk_job_id`) and add `GET /api/v3/-/bulk/-/jobs/{identifier}` to the reference, using the Product Bulk and Bulk Jobs specs alongside the baseline. | Msg 3 |
| D12 | Scope | Document the read-only users and memberships list and lookup endpoints for the current account: account managers only; other authenticated callers get `403`. Extend the baseline with the Accounts spec; use the HTML for permissions and examples. | Msg 3 |
| D13 | Scope | Add `GET /api/v3/-/auth-context` to the reference and link it from the authentication guide, with a short request and response example. Any authenticated caller can use it without an additional scope; it returns the caller's user, membership, account and the scopes granted to their credential. | Msg 3 |
| D14 | Scope | Flag the generic `/{path}` routes in the new exports for review instead of publishing them as separate endpoints. | Msg 3 |
| D15 | Factual | MCP: keep Copilot Studio separate from Microsoft 365 Copilot Chat. The Studio steps don't apply to Copilot Chat; Core is checking whether the custom federated connector's OAuth requirements can be supported. | Msg 1, §3 |
| D16 | Scope | MCP: prepare a short change-history note (the product's Versions tab shows the Plytix user and the MCP client, such as "via Claude", not the AI model). Available in Dev, planned for production on December 14. Hold it until the rollout is confirmed. | Msg 1, §3 |
| D17 | Question | Say when the current MCP changes are on main and which commit to deploy. | Msg 1, §3 |
| D18 | Question | API V3 docs ready for the beta by Monday, December 21, kept staged until the rollout is confirmed. Say what can close by then and what's still needed. | Msg 1, closing |
| D19 | Factual | Recheck the appendix examples against the beta build and flag anything that differs. | Msg 2 |
