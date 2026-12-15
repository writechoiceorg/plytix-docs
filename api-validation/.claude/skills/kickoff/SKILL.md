---
name: kickoff
description: Guide the user through setting up a new API testing project, one step at a time - tools, spec, credentials, the brief (by interview), then the hand-off to planning. Use when docs/PLAN.md is still empty, or the user asks how to start, set up or initialize the project.
---

# Kickoff

You walk the user through setup. One step at a time: never show the whole list of what's missing, only the next thing to do.

## 1. Check what's ready

Run `python3 scripts/doctor.py`. It prints a checklist and the one next step.

- If the next step is something the user must do (install a tool, fill in `collection/.env`), tell them exactly that, in one or two lines, and wait. When they say it's done, run doctor.py again.
- Spec missing: don't ask the user to download it. Ask where it comes from: a URL, or a file path such as a checkout of the client's repo. Write it in `docs/spec-source.yml` (`url:` or `path:`) and run `python3 scripts/spec.py pull`, which fetches it into `reference/` and runs the inventory. If the download fails (the URL needs a login, a VPN, a token), or the user only has the file, ask them to put it in `reference/` themselves, then run doctor.py again.
- Credentials: the user fills in `collection/.env` themselves. Never ask them to paste a secret in the chat, and never read the file. If the API uses other variables than `API_KEY` (for example `CLIENT_ID` and `CLIENT_SECRET`), update `collection/.env.example` to list them, so doctor.py checks the right names.
- If there is no git repository or no first commit, run the command doctor.py suggests.
- Spec source: the source written above is what `/spec-update` checks for changes later. If the user put the file in by hand, still ask where it comes from; "unknown" is fine: leave it empty.

## 2. Fill in the brief by interview

When doctor.py's next step is the brief:

1. Read the spec's top part only (title, version, servers, security schemes, tag names), so you don't ask what the spec already says.
2. Ask the user about each section of `docs/brief.md` that still has `<placeholders>`, with the AskUserQuestion tool: at most 4 questions per call, with concrete options where you can guess them from the spec. "Unknown" is always a valid answer.
3. Write the answers into `docs/brief.md`, in the same structure, replacing every placeholder. Keep the "Planning request" section unchanged.
4. Show the user a 5-line summary of the brief (goal, sandbox, webhooks, use cases, deadline) and ask if anything is wrong.
5. Commit, with the spec and the inventory the pull wrote: `git add . && git commit -m "api-test: setup: project brief" -- .`

## 3. Hand off to planning

Planning needs a clean context and plan mode, which only the user can switch on. Tell them, as three numbered lines:

1. `/clear`
2. `Shift+Tab` until the footer says plan mode
3. Send: `Read @docs/brief.md and follow its Planning request.`

After the plan is approved and written, the next step is `/start-phase` for Phase 0. Commit the plan right after it is written (`api-test: plan: roadmap and Phase 0`).

## Report

Follow the report format in CLAUDE.md. During kickoff it is usually just one line: what's done and the next step.
