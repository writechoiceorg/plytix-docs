# Bruno YAML (OpenCollection) format, Bruno CLI 3.x

Verified with Bruno CLI 3.2.0. Scaffolded files already follow this; use it when editing.

## Request file

```yaml
info:
  name: PET-POST-001 Add a new pet     # must start with the case ID (or "UC-NNN Step N - ")
  type: http
  seq: 1                               # order inside the folder (flows run in this order)
  tags:
    - case                             # or: flow, UC-001, manual
    - PET
    - happy

http:
  method: POST
  url: "{{base_url}}/pet/{{pet_id}}?status=available"
  params:                              # query params also appear in the url
    - name: status
      value: available
      type: query
  headers:
    - name: content-type
      value: application/json
    - name: idempotency-key
      value: "{{$randomUUID}}"
  body:
    type: json
    data: |-
      {
        "name": "Rex"
      }
  auth: inherit                        # or: none (auth cases)

runtime:
  variables:                           # request-scoped values
    - name: amount
      value: "100"
  scripts:
    - type: before-request
      code: bru.setVar("order_ref", "test-" + Date.now());
    - type: after-response             # keep values for later steps
      code: |-
        bru.setVar("pet_id", res.body.id);
    - type: tests                      # for checks assertions can't express
      code: |-
        test("tags are kept", function () {
          expect(res.body.tags).to.have.length(1);
        });
  assertions:
    - expression: res.status
      operator: eq
      value: "200"
    - expression: res.body.id
      operator: isNumber
    - expression: res.body.status
      operator: eq
      value: available

settings:
  encodeUrl: true
  timeout: 0
  followRedirects: true
  maxRedirects: 5

docs: |-
  What this case proves, and how the live API differs from the spec.

examples:                              # written by scripts/record.py; don't hand-edit "run ..." entries
  - name: run pass 2026-10-14
    request: { url: ..., method: POST, headers: [...], body: { type: json, data: ... } }
    response: { status: 200, statusText: OK, headers: [...], body: { type: json, data: ... } }
```

## Assertion operators

`eq`, `neq`, `gt`, `gte`, `lt`, `lte`, `in`, `notIn`, `contains`, `notContains`, `length`, `matches`, `notMatches`, `startsWith`, `endsWith`, `between`, `isEmpty`, `isNotEmpty`, `isNull`, `isUndefined`, `isDefined`, `isTruthy`, `isFalsy`, `isJson`, `isNumber`, `isString`, `isBoolean`, `isArray`. Values are strings in YAML (`"200"`).

## Variables

- `{{base_url}}`, fixtures: `collection/environments/<env>.yml`.
- Secrets: `collection/.env` → `{{process.env.API_KEY}}` in the environment file.
- Runtime values set with `bru.setVar("x", ...)` are available as `{{x}}` to every later request in the same `bru run`.
- Built-ins: `{{$randomUUID}}`, `{{$timestamp}}`.

## Gotchas

- Bruno reports a request as "pass" even when an assertion fails; `record.py` checks assertions itself, so always trust the run.sh summary.
- Running a folder needs `-r` for subfolders; run.sh adds it.
- Without any assertion or test, record.py marks the request as failed on purpose.
- Bruno masks every value from `collection/.env` everywhere in its report, even inside unrelated text (`WEBHOOK_RELAY=none` turns the word "none" into `********`). Harmless, but don't be surprised by it in summaries.
