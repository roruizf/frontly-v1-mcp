# Example: a client portal (the demo app)

The demo app used throughout this documentation: a small portal for **Northwind Studio**, a fictional web studio.
Live at <https://frontly-mcp-demo.frontly.ai>; its pages as JSON files are in
[`examples/frontly-mcp-demo/`](https://github.com/roruizf/frontly-v1-mcp/tree/main/examples/frontly-mcp-demo) and
the script that builds it is
[`tools/pages/demo_portal.py`](https://github.com/roruizf/frontly-v1-mcp/blob/main/tools/pages/demo_portal.py).

## Data

One Google Sheet with fictional data:

| Tab | Rows | Column types set |
|---|---|---|
| Clients | client, contact, e-mail, phone, city, since | `Since` date |
| Projects | code, project, client, status, start, due, budget, progress | `Status` options, dates, whole numbers |
| Tasks | task, project code, owner, status, due, hours | `Status` options, `Hours` decimal |
| Requests | what the public form stores | `Service` options, `Budget` whole number |
| Quote / Quotes | the pricing formulas, and the saved quotes | see the [quote calculator](quote-calculator.md) |

## How it was built

1. **Create the app** with the Google connection copied from an app that has it:
   `create_app("Frontly MCP Demo …", "frontly-mcp-demo", copy_integrations_from=<app id>)`.
2. **Import the tabs** with `connect_google_sheet`, then **set the column types** with `set_column_types` and the
   date format with `update_app_settings({"date_format": {"inputDate": "YYYY-MM-DD", "inputTime": "HH:mm"}})`.
3. **Compose four pages** with `compose_page`, one call each:

    | Page | Blocks |
    |---|---|
    | `projects` | title, four `Stat` cards in a row, projects `Table` (searchable) next to a doughnut `Chart` |
    | `tasks` | title, four `Stat` cards, tasks `Table` |
    | `request` | public `Form` (create) with [field rules](../guide/fields.md): required name, optional company, e-mail, service options, optional whole-number budget |
    | `quote` | public `QuoteCalculator` (see the [quote calculator](quote-calculator.md)) |

4. **Make the data public** where public pages read it:
   `set_data_source_options(<id>, {"allow_public_access": true})` on Clients, Projects and Tasks. Requests stays
   private: the form only adds rows.
5. **Test like a visitor** with `check_page`, signed out, on desktop and phone: the tables and stats show the data;
   the empty form shows its required messages; a good submission stores a row with the right types. Test rows are
   deleted with `delete_row`.

## Signed-in part (0.2.0)

Built by [`tools/pages/demo_users.py`](https://github.com/roruizf/frontly-v1-mcp/blob/main/tools/pages/demo_users.py)
(dry run by default, `--yes` writes):

| Piece | How |
|---|---|
| User field *Team* and groups *Team* and *Managers*, each with its default page | `set_user_fields`, `set_user_groups` ([Users and access](../guide/users.md)) |
| `my-tasks` (Team and Managers): the signed-in user's tasks only, a note shown only to the design team, a read-only detail view | hidden filter `{{ user.first_name }}`, `show_if`, `permissions` ([Conditions](../guide/conditions.md)) |
| `team-overview` (Managers): every task, a *How we work* modal and one card per task | [custom blocks](../guide/building-pages.md#custom-blocks), standard and repeating |
| `clients`, `clients-detail`, `clients-form` (Managers) | [`scaffold_crud`](../guide/building-pages.md#a-whole-crud-in-one-call-scaffold_crud) |
| The *Client* column on the public Tasks page | a [relation](../guide/data.md#relations-between-data-sources) Tasks → Projects (`Project__Client`) |
| Spanish validation message, search box and no-results text | [translations](../guide/translations.md) |
| Test users with invented names and `@example.com` addresses | `create_user`; pages checked with `check_page(as_user=...)` |

## Lessons

- **A public page shows no data until its data sources allow public access.** The page loads, the stats say 0 and
  the table says "No results". `validate_page` now warns about it.
- **The inserted `frontly_id` column can inherit a date format.** If the sheet's first column held dates, the new
  column A shows id 1 as `1899-12-31` and the next row gets a duplicate id. Format column A as a plain number right
  after importing.
- KPI cards need `size: "extraSmall"` and a row that does not wrap.
- The `columns` shorthand hides every column you do not list.
- Sheet formulas that are not `ARRAYFORMULA` leave new rows empty: fix it in the sheet, not in Frontly.
- Frontly lets anyone edit and delete records in a list block's detail view unless you say otherwise: public lists
  here use `permissions: {"edit": false, "delete": false}`.
- A signed-in user with no group sees every page: give every user a group.
