# frontly-v1-mcp

**Build and maintain Frontly V1 apps by talking to Claude.** `frontly-v1-mcp` is an unofficial MCP server and
command-line tool for the classic Frontly editor (`app.frontly.ai`). With it, an AI agent can read your apps,
create pages, connect Google Sheets, set up users and who sees what, style everything and check the result on a real screenshot, with a dry run
and a local backup before every change.

> [!WARNING]
> Unofficial. It talks to the same private API as the Frontly web editor, found by reading the editor's code.
> Frontly can change that API at any time. It covers **Frontly V1 only**, not `v2.frontly.ai`.

## What you can do with it

| You ask Claude… | What happens |
|---|---|
| "Redesign the *Clients* page with KPIs, a searchable table and a form" | Claude reads the app and its data, composes a new page, validates it, saves it with a backup and shows you a screenshot. |
| "Build a public quote calculator from my pricing sheet" | Claude copies the sheet, connects it to a new app, builds the page and tests a quote end to end. |
| "Hide the *notes* column and rename the table" | One block changes; you see the diff first. |
| "Add a *Clients* section that only managers can see and edit" | One call builds the list, detail and form pages, limits them to the *Managers* group and adds them to the menu; Claude then tests it signed in as a test manager. |
| "Show the *Edit* button only to the design team" | A display condition on `{{ user.Team }}`; the validator warns about anything left open to everyone. |
| "Undo that" | The page goes back to its previous version from the local backup. |

## How it fits together

```mermaid
flowchart LR
  you([You]) -- plain language --> claude[Claude]
  claude -- MCP tools --> mcp[frontly-v1-mcp]
  mcp -- dry run, diff, backup --> api[(Frontly V1 API)]
  api --> app[Your Frontly app]
  mcp -- screenshot --> claude
  sheets[(Google Sheets)] <--> app
```

## Where to go next

- **New here?** [Install it](getting-started/installation.md), [connect it to Claude](getting-started/connect-claude.md)
  and follow the [quickstart](getting-started/quickstart.md).
- **Building something?** Read [Building pages](guide/building-pages.md), [Data and Google Sheets](guide/data.md),
  [Users and access](guide/users.md) and the [example prompts](guide/prompts.md).
- **Looking something up?** The [MCP tools](reference/mcp-tools.md), the [CLI](reference/cli.md) and the
  [block catalog](blocks/README.md).
