# How it works

## The editor's own API

The Frontly V1 editor is a web app that talks to a private API. `frontly-v1-mcp` sends the same requests the editor
sends, signed with your `accessToken`.

- **Reading.** The editor downloads the whole app at once (`GET /config/`): pages, blocks, actions, data sources,
  styling. The response is encrypted with a key that ships with the editor; the client decrypts it and caches it
  for a minute.
- **Writing a page.** Saving sends the **complete page** (`POST /page/`): every block and every action. Anything
  missing from the JSON disappears from the page. That is why every write starts from the current page.
- **Other writes.** Creating, duplicating and deleting pages, app settings, Google Sheets import and row
  operations each have their own endpoint. The [internal API](../API.md) lists them and which ones were verified.

## What a page is

A page is JSON: a list of blocks (`Table`, `Form`, `Stat`, `Chart`, `QuoteCalculator`…), a list of actions
(what buttons and forms do) and page settings. Blocks stack from top to bottom; side-by-side blocks go inside a
`Row`. The [page and block format](../BLOCKS.md) and the [block catalog](../blocks/README.md) describe every
property, taken from the editor's own property panels.

## The safety net

```mermaid
flowchart LR
  a[Change requested] --> b[Read current page]
  b --> c[Expand shorthands]
  c --> d{Validate}
  d -- errors --> x[Refused, nothing written]
  d -- ok --> e[Diff]
  e -- dry run --> y[Shown to you]
  e -- confirmed --> f[Local backup] --> g[Save] --> h[Cache refreshed]
```

Every write tool has `dry_run`, and it is on by default. Validation catches unknown blocks, wrong data source ids,
column keys that do not exist, actions that point nowhere and layout mistakes. See [Safety](safety.md).

## Pieces of the repository

| Part | Role |
|---|---|
| `frontly/client.py` | API client: sign-in, decryption, cache, backups, page and block edits, Google Sheets |
| `frontly/validate.py` | checks a page against the block catalog and the app's data |
| `frontly/compose.py` | turns a compact layout into a full page (ids, rows, actions) |
| `frontly/shorthand.py` | `columns`, `fields`, `filters` shorthands and the page diff |
| `frontly/themes.py` + `themes/` | visual themes |
| `frontly/screenshot.py` | screenshots of the live page |
| `frontly/server.py` | the MCP server (the tools Claude uses) |
| `frontly/cli.py` | the `frontly` command |
| `docs/blocks/` | block catalog generated from the editor's code |
