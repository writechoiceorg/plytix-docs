---
name: webhook-tester
description: Set up, capture and validate the API's webhooks - capture server and relay, contracts (JSON Schema) for each event, signature verification, automated wait steps in Bruno flows, and the generated webhook reference for the docs. Use when the API sends webhooks or callbacks, when an action returns 202/204 and the result arrives later, or when a webhook check fails.
---

# Webhook tester

Webhooks are tested inside use-case flows: a step triggers the event, the next step waits for it and asserts it validated. The capture server does the validating, so a Bruno step only has to check `res.body.validation.ok`. Your job is the judgment: the right contract, the right correlation, and what a failure means.

What the server checks on every event it hands to Bruno:

| Check | Fails when | Usually means |
| --- | --- | --- |
| type | the event type isn't the expected one | wrong expectation, or the API sends a different event |
| match | a correlation field differs (e.g. `data.charge`) | the wait step picked the wrong event (fix the match) |
| contract | the payload breaks the JSON Schema (type, required, enum, format) | `spec-mismatch` (or the contract is wrong) |
| undocumented fields (warning) | the payload has fields the contract doesn't describe | `docs-gap` |
| signature | the HMAC doesn't verify | wrong secret or scheme in webhooks/config.yml, else `api-defect` |
| delivered once (warning) | the same event id arrived more than once | retries or duplicates: integrators must deduplicate; document it |
| latency | (information) time from trigger to delivery | |

## 1. Setup (once per project, usually its own phase)

1. **Find the events.** `python3 scripts/inventory.py` copies every event the spec documents (OpenAPI `webhooks:` or `callbacks:`) into `webhooks/contracts/<type>.schema.json` (`x-source: spec`) and `ledger/events.csv`. If the spec has none, list the events from the client's docs and ask the user which matter.
2. **Configure** `webhooks/config.yml`: where the event type and event id are in the payload, and the signing scheme. Pick the preset that matches the provider's docs; never guess a scheme. Put the signing secret in `collection/.env` as `WEBHOOK_SECRET` (the user does this; never print it).
3. **Choose the relay** (`WEBHOOK_RELAY` in `collection/.env`):
   - `smee` (default): stable public URL, registered once. It re-serializes the JSON, so signatures can't be proven byte-exact through it; the check shows a warning instead of failing.
   - `cloudflared`: byte-exact tunnel, no account, but a new URL every start (register it again each time). Use it at least once to prove signatures.
   - `none`: the provider can reach this machine directly.
4. **Start and register.** `scripts/webhooks.sh start`, then `scripts/webhooks.sh url`. The user registers that URL in the provider's dashboard and subscribes to the events (write the exact clicks in docs/config.md "Async and webhooks").
5. **Prove the pipe.** `scripts/webhooks.sh test` sends a signed test event through the public URL and validates it. Then trigger one real event and check `python3 scripts/webhooks.py list`.

## 2. Contracts

Every event type needs a contract; the source decides how much it proves:

| `x-source` | Comes from | Trust |
| --- | --- | --- |
| `spec` | the client's OpenAPI spec (inventory.py) | authoritative; never edit (a hook blocks it). Differences are findings |
| `docs` | written by you from the client's webhook docs | authoritative once the user confirms it |
| `observed` | `python3 scripts/webhooks.py draft <type>` from a captured event | proves nothing on its own: it only says the payload matches itself |

With no spec contract: write one from the client's docs (`x-source: docs`): types, required fields, enums, formats, and a `description` for each field (descriptions go straight into the docs). If there are no docs either, draft from a capture, then tighten it with the user and say clearly in the report that the contract is observed only.

## 3. Wait steps in flows

1. Build the trigger step as usual (flow-builder skill). It must keep the ID the event will mention (`bru.setVar("charge_id", res.body.id)`).
2. `python3 scripts/scaffold.py webhook UC-NNN <event.type> --match "data.charge={{charge_id}}"`. This creates the wait step and stamps the trigger time on the previous step (`webhook_since`), so older events are never picked up. It also waits 2 s after a match (`settle=2`) to catch duplicate deliveries.
3. **Always match** on the resource the flow created. Without a match, any event of that type passes, including another test's.
4. In the wait step, keep what later steps need: `bru.setVar("dispute_id", res.body.event.body.data.id);`. Write the `docs` field for an integrator: when the event arrives, what to do with it, which fields matter, and that they must deduplicate on the event id.
5. Run the flow twice (`scripts/run.sh flows/<folder>`). The server must be running; run.sh refuses otherwise.

## 4. Reading results and classifying

`run.sh` prints the validator's own reason for failures and its warnings. Then:

- **Contract failure** → check the contract first. If it's `spec`/`docs` and the payload differs: `spec-mismatch`. Record it at once, so the evidence is that run:
  `python3 scripts/ledger.py set <event.type> failure_category=spec-mismatch`
  `python3 scripts/ledger.py finding --ref <event.type> --category spec-mismatch --summary "<event> sends <field> as Y" --expected "<field>: X, as the contract says" --actual "<field>: Y"`
- **Undocumented fields** (warning) → one `docs-gap` finding per event type, listing the fields.
- **Signature fails** through `none`/`cloudflared` → re-check config.yml against the provider's docs and the secret (ask the user to confirm it). Still failing with the right scheme and secret: `api-defect`. Through `smee` it's only a warning: re-test with `cloudflared`.
- **Timeout, nothing arrived** → URL not registered, event not subscribed, relay down (`scripts/webhooks.sh status`), or the action doesn't send that event. The 504 body lists what did arrive.
- **Timeout, other events arrived** → wrong expected type or match values; compare with `python3 scripts/webhooks.py list` and `show <n>`.
- **Duplicates** (warning) → note it in the step `docs` (integrators must deduplicate). A finding only if the provider's docs promise exactly-once delivery.
- A wait step created by mistake (typo in the type) leaves a row: `python3 scripts/ledger.py remove <event.type>`.

Re-validate a stored event without re-triggering: `python3 scripts/webhooks.py validate <n> --type <event.type> --match data.charge=<id>`.

## 5. Docs output

`python3 scripts/build_docs.py` writes `webhooks/README.md`: the signature recipe, every event with its fields table (type, required, description, and **Seen**: whether the field appeared in a real captured event), fields seen but not documented, fields documented but never seen, a real example payload and the related findings. That page is the source for the webhook guide; anything marked "never seen" or "observed" must not be published as confirmed.

## Stop and ask the user when

- nothing arrives within 90 seconds after a `scripts/webhooks.sh test` passed (registration or subscription problem only they can fix in the dashboard);
- the signing scheme isn't in the provider's docs;
- an event has no spec contract and no docs (they decide whether an observed contract is acceptable).

## Teardown

`scripts/webhooks.sh stop` at the end of the session. Captured events stay in `results/webhooks/events.jsonl` (git-ignored); the evidence that matters is already saved as Bruno examples.
