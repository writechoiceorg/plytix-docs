---
name: new-usecase
description: Interview the person guiding the test and write a use case request in usecases/ (UC-NNN), ready for approval and for flow-builder.
disable-model-invocation: true
argument-hint: "[short description of the use case]"
---

# New use case

Goal: turn what the person guiding the test has in mind into `usecases/UC-NNN-<slug>.md`, following `usecases/_TEMPLATE.md`. Their idea so far: $ARGUMENTS

1. Next ID: the highest UC number in `usecases/` and `ledger/flows.csv`, plus one.
2. Interview with the AskUserQuestion tool, one topic at a time, only for what is missing: the developer's goal, preconditions, the steps in order, the expected end state, variations, which docs guide it feeds. Offer concrete options taken from the spec (grep `ledger/operations.csv` for candidate operations) instead of open questions.
3. Check each step against the spec. Point out steps with no matching operation, steps that look async (webhooks) or need a browser, and missing steps the API requires (e.g. "evidence needs an uploaded document first").
4. Write the file. Leave `Approved by:` empty unless they approve it explicitly in this conversation; then fill in name and date.
5. Register it: `python3 scripts/scaffold.py flow UC-NNN` (creates the flow folder and the ledger row).
6. Commit (`api-test: usecase(UC-NNN): requested`). When the person approves it later, commit again (`api-test: usecase(UC-NNN): approved by <name>`).
7. Reply in the format from CLAUDE.md: the use case file (the person has to read and approve it), the steps in one line each, and what still needs approval.
