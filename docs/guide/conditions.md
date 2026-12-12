# Conditions and record permissions

Frontly V1 shows or hides pages, blocks, form fields, table columns and menu items with **display conditions**,
runs action steps only when their **run conditions** pass, and decides who may create, edit or delete records
with **record permissions**. The tools write all of them with one shorthand.

## Shorthand

| Shorthand | Where | Stored as |
|---|---|---|
| `show_if` | page, block | `displayConditions` |
| `show_if` | an item of `fields` / `columns`, a Menu item | `conditions` |
| `run_if` | an action step (also the `compose_page` step shorthands) | `conditions` |
| `permissions` | list blocks (Table, Grid, Kanban, Calendar, Map, Timeline) | `showCreate` / `showEdit` / `showDelete` + `createConditions` / `editConditions` / `deleteConditions` |

A condition can be written as:

```text
"{{ user.Team }} == Design"                       text: value, operator, value
["{{ params.id }}", "exists"]                      list: value, operator[, value]
{"value1": "{{ record.Hours }}", "operator": "greater_than", "value2": "3"}
```

A list of conditions means **all** of them (AND); `{"any": [...]}` means **any** of them (OR).

```json
{"componentId": "RichText", "content": "<p>Design team: check the style guide.</p>",
 "show_if": "{{ user.Team }} == Design"}

{"componentId": "Table", "spreadsheet": 114985, "onRecordClick": "default",
 "permissions": {"create": false, "edit": "{{ user.Team }} == Design", "delete": false}}
```

`permissions` takes `true` / `false` or conditions for each of `create`, `edit`, `delete`.

## Operators

| Write | Stored | Notes |
|---|---|---|
| `==`, `!=` | `equals`, `does_not_equal` | text, case ignored; `equals` with `A,B` passes when any value matches |
| `>`, `<` | `greater_than`, `less_than` | numbers |
| `contains`, `not contains` | `contains`, `does_not_contain` | |
| `in`, `not in` | `in`, `not_in` | value2 `A,B,C` |
| `exists`, `not exists` | `exists`, `does_not_exist` | no value2 |
| `is true`, `is false` | `is_true`, `is_false` | `true` / `"true"` |
| `length >`, `length <` | `length_greater_than`, `length_less_than` | characters |
| `date equals`, `date after`, `date before`, `date in range` | `date_*` | in range: value2 `start\|end`; dates read in the app date format |
| `array contains`, `array does not contain`, `array contains all`, `array contains any` | `array_*` | comma-separated lists |

The full names (`does_not_equal`, ...) work too.

## How Frontly evaluates them

Read from the editor's runtime and checked on the demo app:

- Both sides are resolved first (`{{ }}` variables, see [Templating](../reference/templating.md)), then compared.
- **If any condition of a list is OR, the whole list is OR.** The validator warns about lists that mix them.
- Conditions without `value1` are skipped; a missing operator means `equals`.
- In the editor every block is shown; conditions apply on the live app.

## Record permissions

> [!WARNING]
> **`showEdit` and `showDelete` default to on.** A Table, Grid, Kanban, Calendar, Map or Timeline whose record
> click opens the default detail view lets the visitor **edit and delete** records. Verified on the demo: a
> signed-out visitor of a public page got editable fields and a *Delete* button. On public pages set
> `permissions={"edit": false, "delete": false}`; the validator warns when a public page with a public data source
> leaves them open.

> [!IMPORTANT]
> **Record permission conditions do not see the record.** The detail view checks them without context, so
> `{{ record.Status }}` is empty there (verified: a rule "edit while Status is not Done" left every record
> editable). Use the user, URL params, cookies or local state (`{{ user.Team }} == Design` works), and limit
> *which* records a user sees with hidden filters instead.

## Verified on the demo app

On *My tasks* (`tools/pages/demo_users.py`), signed in as the test user Omar:

| Omar's `Team` | Design note (`show_if`) | Detail view (`permissions`) |
|---|---|---|
| Development | hidden | read-only, no Delete |
| Design | shown | editable, no Delete |

On the public *Projects* and *Tasks* pages, `permissions={"edit": false, "delete": false}` turned the detail view
into a read-only card.
