# Project config: Plytix

Facts about the API and the environment that every session may need. Keep it short: behavior differences go into findings and request `docs` fields, not here.

## Environments

| Name | Base URL | Notes |
| --- | --- | --- |
| sandbox | <url> | <resets nightly? rate limits?> |

## Authentication

- Method: <API key header / OAuth client credentials / ...>
- Variables in `collection/.env`: <API_KEY, CLIENT_ID, ...>
- Token lifetime and refresh: <...>

## Resource ID prefixes

| Resource | Prefix | Example |
| --- | --- | --- |

## Fixtures (existing test data cases can reuse)

| Variable in sandbox.yml | What it is | State |
| --- | --- | --- |

## Status gating (operations that need a resource in a given state)

| Operation | Needs | How to get there |
| --- | --- | --- |

## Async and webhooks

Machine-readable settings live in `webhooks/config.yml`; this section is for people.

- Where the webhook URL is registered: <dashboard path, e.g. Settings → Webhooks>
- Relay in use: <smee (URL in webhooks/relay-url) / cloudflared / none>
- Signing scheme confirmed in: <link to the provider's docs>
- Retries and delivery guarantees (per the provider's docs): <...>

| Action | Event | Correlate on |
| --- | --- | --- |

## Steps that need a browser or a person

Run these flows with `python3 scripts/browser.py UC-NNN`. Note whether the provider accepts `http://localhost:3002/return` as a return URL (if not, which URL it accepts), and the test cards that trigger each path (challenge, frictionless, decline).

| Flow / operation | Why | Instruction |
| --- | --- | --- |
