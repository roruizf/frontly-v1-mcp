# Quickstart: your first page

This walk-through builds a small dashboard page in about ten minutes. Use a test app.

## 1. Look at the app

Ask Claude:

> Read app 12345 with the frontly-v1 tools: list its pages and data sources, with three sample rows of each.

Claude calls `get_app` and `list_data_sources`. Note the **column keys** it reports (for example `name`,
`status`, `due_date`): blocks use those keys, not the column titles shown in the sheet.

## 2. Ask for the page

> Create a new page "Projects overview" at route `projects-overview`. Put a row of KPIs on top (number of
> projects, number in progress), then a table of the Projects data source showing only name, status and due date,
> and a button that opens the create form. Use the modern-light theme. Dry run first and show me the diff.

Claude creates the page (`create_page`), describes the layout with `compose_page` and runs it with `dry_run=True`.
The answer lists the blocks it will add and any warnings, for example a column key that does not exist.

## 3. Save and look at it

> Looks good, save it and send me a screenshot on desktop and on a phone.

A backup of the app is written to `backups/` before the save. The screenshot comes from the live page, so you
see exactly what your users will see.

## 4. Change something small

> Rename the table to "Active projects" and hide the due date column.

Only that block changes (`update_block`). If you do not like it:

> Undo the last change on that page.

Claude uses `rollback_page` with the backup taken before the change.

## Do the same from the command line

```bash
frontly page-create "Projects overview" projects-overview
frontly page-get <page id> -o page.json      # edit page.json
frontly page-save page.json                  # dry run: validation + diff
frontly page-save page.json --yes            # save (backup first)
frontly screenshot <page id> -o desktop.png
frontly screenshot <page id> -o phone.png --width 390
```

See the [CLI reference](../reference/cli.md) for every command.
