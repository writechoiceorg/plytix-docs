---
name: replan
description: Update docs/PLAN.md after a phase - mark it done, adjust the roadmap with what was learned, detail only the next phase.
disable-model-invocation: true
---

# Re-plan

Work in plan mode. Read docs/brief.md, docs/PLAN.md, the last entries of docs/PROGRESS.md, docs/config.md, and the output of `python3 scripts/status.py`. Then update docs/PLAN.md:

1. Mark the finished phase as done in one line, linking to PROGRESS.md.
2. Update the roadmap with what was learned: add, remove, split or reorder phases (e.g. a tag that needs fixtures first, a flow that turned out to need webhooks).
3. Detail ONLY the next phase: goal, inputs, tasks, outputs, done criteria with the command that proves each, out of scope. For testing phases, done criteria normally are: `status.py --tag <TAG>` shows no not-tested cases, `check.py` shows 0 errors, findings recorded.
4. Update open questions: remove answered ones, add new ones, say which phase answers each.
5. List new script opportunities: steps you saw repeated by hand.

Do not rewrite finished phases. Once the user approves, commit (`api-test: plan: <what changed>`). Then report in the format from CLAUDE.md: what changed in the roadmap and why, open questions for the user, and the next step (`/clear`, then `/start-phase`). At most 6 lines.
