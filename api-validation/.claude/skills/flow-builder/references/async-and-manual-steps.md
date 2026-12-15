# Steps that are not a plain request

## Webhooks (async results)

Some actions return `202`/`204` and deliver the real result later by webhook. Use the webhook-tester skill: `scripts/scaffold.py webhook UC-NNN <event.type> --match "<field>={{id}}"` creates a wait step that the local capture server answers with the event and its validation (contract, signature, correlation, duplicates).

## Steps that need a person (hosted page, 3DS challenge, OAuth consent)

`python3 scripts/browser.py UC-NNN` runs the whole flow: the automated steps run by themselves, and at the browser step a local page (http://localhost:3002/) tells the person what to do, opens the page for them, and catches the return. The flow is marked `pass` when every step passed. `run.sh` leaves these flows out of `all` and `todo` and refuses to run their folder, because the steps after the browser step need it done first.

Build the flow so the runner can drive it:

1. **The step that starts it sends the return URL as `{{return_url}}`** (`"return_url": "{{return_url}}"`, or `term_url`, `redirect_urls.success`...). The runner sets it to its own `http://localhost:3002/return`. Put a value the provider accepts in the environment file (`return_url`, e.g. `https://example.com/hosted-return`), used when the flow runs without the runner.
2. **Keep what the browser needs** with one plain `bru.setVar` per value: `bru.setVar("hosted_url", res.body.url);`. The runner carries values between steps by reading exactly this form (one variable, one response field, dotted or indexed). Anything computed in a script isn't carried.
3. **The browser step** (`scaffold.py step ... --manual`) describes what the browser does, as a request:
   - open a page: `method: GET`, `url: '{{hosted_url}}'` (hosted checkout, hosted token page, OAuth consent);
   - post a form, like a 3DS challenge to the bank's page: `method: POST`, `url: '{{acs_url}}'`, body `type: formUrlEncoded` with `data:` a list of `name`/`value` (`PaReq: '{{pareq}}'`, `MD: '{{md}}'`, `TermUrl: '{{return_url}}'`). The runner submits it from the browser.
   - `docs`: the exact instruction the person sees ("Use card 4000 0000 0000 3220, then click Complete"). Test cards are not secrets; credentials are, and never go here.
4. **The steps after it use what came back**: each parameter of the return (query string or posted form) is a variable `return_<name>` (`{{return_status}}`, `{{return_PaRes}}`), and all of them are in `{{return_params}}` (JSON). Assert the end state, e.g. `res.body.status eq AUTHORISED`.
5. The flow is `automation: partial`. The runner records each step through `run.sh` as usual, and saves what the provider sent back in `results/<time>-browser-UC-NNN.json`. That file shows the real return parameters: use it to write the step `docs` and the guide.

If the provider refuses a localhost return URL: `browser.py UC-NNN --return-url https://example.com/hosted-return`. The person then pastes the address they landed on into the runner page, and the runner reads its parameters.

Some providers send the result to the return URL as a POST, and create the payment under a new ID (Apexx's hosted page does both). With a return URL that isn't the runner, those values are lost: the person lands on a page with an empty address. Don't depend on them. Every step gets `{{run_id}}`, unique to the run: send it in a reference the first step creates (`"merchant_reference": "uc005-{{run_id}}"`) and look the result up by it in the step after the browser (`GET /transaction/organisation/uc005-{{run_id}}`). The person then clicks "I've finished in the browser, continue" on the runner page.

Not covered yet: steps where the browser runs the provider's JavaScript SDK (a card form or a 3DS 2 library that returns a token to your page). Those stay manual: run the steps before, do the browser part, then run each later step by file with `scripts/run.sh "flows/<folder>/Step N - ....yml" --env-var name=value`, and set the flow status yourself: `python3 scripts/ledger.py set UC-NNN status=pass verified_on=<date> note="step N done by hand"`.

## Steps that need a file upload

Use a multipart body in the step (see Bruno docs for `multipartForm`), with the file kept in `collection/fixtures/`. Never upload client data.
