---
name: client-report
description: Prepare reports/report.md for the client - group open findings and blocked cases into issues by root cause, written in the client's words with what we need from them, then review it as an outsider. Use before sending results to the client, when the user asks for the client report, or when check.py says findings are not in the client report yet.
---

# Client report

`reports/report.md` is what the client reads. It's generated from `ledger/issues.csv`: one issue per root cause, grouped by who acts (`engineering` fixes the API, `docs` corrects the spec or docs, `account` sets up the test account). Findings and blocked cases reach the report only through an issue. `reports/findings.md` stays the team's detailed page.

The reader is a developer or manager on the client's side who never saw our tests. They don't know our IDs, categories, severity words, Bruno, or the ledger.

## Steps

1. **What's missing.** `python3 scripts/check.py` lists open findings not in the report yet. `python3 scripts/ledger.py show I-NNN` shows what an existing issue holds. Read each unlinked finding with `ledger.py show F-NNN` (summary, expected, actual), not the whole CSV. List blocked cases with `python3 scripts/status.py`.

2. **Group by root cause.** One issue per cause, not per endpoint or per finding:
   - The same wrong behavior on many endpoints (missing API key returns 400 instead of 401 everywhere) is **one** issue; its endpoints are listed from the linked findings.
   - A feature or provider not enabled on the account ("not authorised to use this service", "provider not configured") is an `account` issue linking the **blocked cases**, never a finding. If such a finding exists, propose dismissing or re-classifying it (`ledger.py set <CASE> status=blocked note="..."`), and say so to the user.
   - Spec-only problems (the spec format, missing `required`, wrong enum names) are `docs` issues.

3. **Write each issue for the client.** Three fields, plain words:
   - `title`: the problem as the client would say it. "Requests without an API key are rejected as malformed", not "X-APIKEY 400 not 401".
   - `impact`: what happens and why it matters to their developers, one or two sentences. Facts we observed, no guesses about their internals ("suggesting a middleware-level behaviour" is a guess: leave it out).
   - `action`: what we need from them, one or two sentences. Concrete: "Return 401 when the key is missing, as the spec documents", "Enable tokenisation on the sandbox account".
   - Never in these fields: F-/K-/case/UC IDs, operationIds, schema class names (`...DTO`), error codes (`TOKENISER_MSG_0010`, `code 116`), our words (blocker, contradiction, api-defect, spec-mismatch, docs-gap). The appendix shows the real responses with their codes.

4. **Show the user the proposed issues before writing them**: a short list, one line each (audience, title, which findings or cases it groups). Adjust to their answer.

5. **Write them.** `python3 scripts/ledger.py issue --audience <audience> --title "..." --impact "..." --action "..." --findings F-001,F-004 [--cases PET-GET-002,UC-003]`. To add to an existing issue: `ledger.py issue I-NNN --findings F-009`. To change wording: `ledger.py issue I-NNN --impact "..."`. To close one the client fixed: `ledger.py set I-NNN status=resolved`.

6. **Summary block.** In `reports/report.md`, write between `<!-- summary:start -->` and `<!-- summary:end -->`: what was tested, the two or three issues that matter most (by their title, not their number), and what happens next. No counts (the line above is generated), no IDs. Everything else in the file is generated: never edit it by hand.

7. **Check.** `python3 scripts/build_docs.py`, then `python3 scripts/check.py`: fix every warning about issue text or the summary (internal IDs, codes, jargon). Then use the results-reviewer agent for a client read of `reports/report.md`.

8. **Commit**: `api-test: report: <n> issues for the client`.

9. **Report back** in the format from CLAUDE.md. "Needs you" always includes: "Review reports/report.md before sending it: read it as the client would." The report is a draft until a person has read it.
