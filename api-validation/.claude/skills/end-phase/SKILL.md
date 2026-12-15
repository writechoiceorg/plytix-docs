---
name: end-phase
description: Close a session or a phase with evidence - checks, generated docs, progress log and a commit.
disable-model-invocation: true
---

# End phase

1. Run `python3 scripts/check.py`. Errors must be fixed or explicitly accepted by the user before going on.
2. Run `python3 scripts/build_docs.py` and `python3 scripts/status.py`.
3. Compare the current phase's done criteria in docs/PLAN.md with the evidence: each one is met (proven by the command output) or not met (what is missing).
4. Use the results-reviewer agent for an independent review if this ends a phase (not just a session).
5. Append to docs/PROGRESS.md: date, what was done, decisions, findings created, the status.py output.
6. Commit everything (docs/standards.md, "Commits"): `api-test: phase <N>: <name> done` when the phase is complete, otherwise the message for the unit of work this session finished.
7. Report in the format from CLAUDE.md. "Done" lists the criteria met; "Needs you" lists criteria not met and any review problems; point to reports/findings.md if there are findings. If the phase is complete, "Next" is: `/clear`, then `/replan`.
