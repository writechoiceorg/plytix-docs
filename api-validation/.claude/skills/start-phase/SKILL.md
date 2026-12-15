---
name: start-phase
description: Start a work session on the current phase of docs/PLAN.md with a clean, small context.
disable-model-invocation: true
argument-hint: "[tag code or UC-NNN to focus on, optional]"
---

# Start phase

0. If docs/PLAN.md still says "Empty until", the project isn't set up: follow the kickoff skill instead.
1. Read the CURRENT phase in docs/PLAN.md only (not finished phases) and the last entry of docs/PROGRESS.md.
2. Run `python3 scripts/status.py` and `python3 scripts/status.py --todo` (add `--tag $ARGUMENTS` if a tag code was given).
3. If `git status` shows uncommitted work from an earlier session, commit it first (docs/standards.md, "Commits") and say so in one line.
4. Reply in at most 6 lines: the phase goal, what's left for this session (focus: $ARGUMENTS), what "done" means in plain words, and the first action you propose. Wait for the go-ahead.

Remember: one tag or one flow per session; delegate testing to the tag-tester or flow-tester agent so this session stays small. After the agent returns, commit its work, then report in the format from CLAUDE.md.
