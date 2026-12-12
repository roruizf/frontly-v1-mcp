# Safety

Frontly has no undo for most API writes, so the tool brings its own.

## Defaults that protect you

- **Allowed apps and read-only mode.** With `FRONTLY_ALLOWED_APPS=12345,67890` every write to another app is
  refused, whatever the prompt says; creating apps is refused too. `FRONTLY_READONLY=1` refuses all writes. Reads
  are never limited. Set them in `.env`.

- **Dry run first.** Every write tool defaults to `dry_run=True` and the CLI needs `--yes` to write. A dry run
  validates and returns the diff: blocks added, removed or changed, actions and page settings.
- **Backup before every write.** The full app config is saved to `backups/<app id>/<time>-<label>.json` first.
- **Validation refuses broken pages.** Errors stop the save; warnings are returned for you to read.
- **Deleting pages is guarded.** Claude can delete only pages it created in the same session, or a page whose exact
  name you confirm.
- **No app or data source deletion.** There is no tool for it.
- **Rows are checked and shown first.** `create_row` and `update_row` check column types; `update_row` and
  `delete_row` show the current row in their dry run.

## Undo

| Situation | Tool |
|---|---|
| A page change went wrong | `rollback_page` puts the page back in place, same id, from a local backup |
| A page was deleted | `recreate_page` brings it back from a local backup, with a new id |
| You want an older server-side version | `page_history` + `restore_page_version` (creates a new page) |

`list_backups(page_id=…)` shows which backups contain a page.

## Good habits

- Work in a **test app** or on a **copy** of a page (`duplicate_page`) until you trust the result.
- Run `backup_all_apps` (or `frontly backup-all`) before a long session.
- Keep `backups/` and `.env` out of git (they are ignored by default). Backups contain your data and the
  integration keys of your apps.
- Ask Claude to send a screenshot before you share a page.
