# Held: change history for Plytix MCP changes

**Status:** Held. Don't publish until Plytix confirms the production rollout, planned for December 14, 2026 (David, 2026-12-04, item D16 in `materials/project-references/brief/2026-12-04-david-december-update.md`). Tracked as FB-074 in `feedback-flags.md`.

**Source:** David: "the product's Versions tab shows the Plytix user and the MCP client used, such as 'via Claude,' not the specific AI model. This is available in Dev and planned for production on December 14, so please hold that note until the rollout is confirmed." Background on the Versions tab: `materials/help-center/user-last-modification.md` (help center, unverified).

**When the rollout is confirmed:**

1. Test it: make a change through the Plytix MCP from Claude and from one other client, then open the product's **Versions** tab and check the exact wording, and what the change-source column shows (the help center lists import, bulk action, API, and manual).
2. Adjust the wording below to what the tab shows, then add section A to `fumadocs/content/docs/guides/mcp/tools.mdx` after "To stop your assistant from using the Plytix MCP…" and entry B to `fumadocs/content/docs/guides/mcp/changelog.mdx`, using the actual rollout date.
3. Run the reviewer skill on both pages, and resolve FB-074.

## A. Capabilities and permissions, new section

```mdx
## See what your assistant changed

Changes your assistant makes to a product through the Plytix MCP appear in that product's **Versions** tab in Plytix. Each version shows the Plytix user you connected with and the AI application used, such as "via Claude". It doesn't show which AI model made the change.

To learn what else the **Versions** tab shows and how far back it goes, see [Viewing version history and changes](https://help.plytix.com/en/user-last-modification) in the Plytix Help Center.
```

Notes:

- Scope is products only, because David's message names "the product's Versions tab". Don't extend it to assets, lists, or other items without a source.
- "The Plytix user you connected with" is the user who signed in with OAuth, matching the wording on Connect your AI assistant.
- If Plytix confirms the label differs per client (for example, Claude Desktop and Claude Code), add one example per client instead of "such as".

## B. Changelog entry

```mdx
## December 14, 2026

- **Added:** A product's **Versions** tab in Plytix now shows the AI application used for changes made through the Plytix MCP, such as "via Claude", next to the Plytix user. See [Capabilities and permissions](/mcp/tools#see-what-your-assistant-changed).
```

No **Action required** line: readers don't need to reconnect or change a workflow.

## Open questions for Plytix (before publishing)

- Has the production rollout happened, and on what date?
- What label does each client get: is it the name the client reports when it connects (so Claude Desktop and Claude Code may both show "via Claude"), and what do ChatGPT and Copilot Studio show?
- In the change-source column, do MCP changes show as **API**, or as a separate source?
