# Apps as code

Keep each app's pages as JSON files, review changes as diffs, and push them back. Useful for version control (a
private git repository), for reviewing what the agent changed, and for rebuilding a page.

```bash
frontly pull --dir apps          # apps/<subdomain>/app.json, data_sources.json, pages/<route>.json
# edit a page file, or let the agent do it
frontly diff --dir apps          # block-level changes, new local files, pages missing locally
frontly push --dir apps          # dry run: validation + diff per page
frontly push --dir apps --yes    # save the changed pages (backup first)
```

The MCP tools are `pull_app`, `diff_app` and `push_app`.

- **Only pages are pushed.** App settings and data sources are written for reference; `diff` reports settings that
  differ, but you change those on purpose with `update_app_settings` or `set_column_types`.
- **Secrets are removed** from `app.json` (API keys, tokens, webhook URLs) and `data_sources.json` has no rows.
  The files still describe your app: keep them in a **private** repository. In this repository `apps/` is ignored.
- A page file without a matching live page is reported as `new_local` and skipped: create the page first.
