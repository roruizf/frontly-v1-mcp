# Templating: `{{ }}` variables

Frontly V1 replaces `{{ ... }}` in almost every text property: block texts and labels, step fields, filters, URL
params. Read from the editor bundle's template resolver and checked live on the demo app's `gallery-*` pages
(2026-12-12) where marked ✓.

## Syntax

- `{{ path.to.value }}`: dots go into objects; numbers index lists (`{{ step.1.Client }}`).
- `{{ path || fallback }}`: the fallback is used when the value is empty. ✓
- `{{ localState.n.increment.1 }}` / `.decrement.N`: arithmetic on a value (an empty value counts as 0). ✓
  There is no pipe syntax: `{{ n | increment 1 }}` is printed as text. The validator warns about it.
- A `{{ ... }}` is always evaluated, even inside a RichText paragraph that only wants to show it: an unknown
  path turns into an empty string. Escaping with `&lt;` does not help. Write the variable name without the braces
  when you only want to show it.

## Contexts

| Variable | Value | Verified |
|---|---|---|
| `record.<field>` | the row in a list block (card, table row, record click action) | (used by detail views) |
| `detail.<field>` | the record open in a detail view | |
| `form.<key>` | values of the form being edited, **and of standalone Input / Select / TextArea / Switch blocks** (by their `key`) | ✓ |
| `input.<key>` | inputs of a reusable custom block (not standalone inputs) | ✓ (empty for standalone inputs) |
| `params.<name>` | URL query params (`NAVIGATE` `urlParams`) | ✓ |
| `localState.<key>` | page state set by `LOCAL_STATE` | ✓ |
| `step.<N>` / `step.<N>.<field>` | output of the N-th step of the running action (1-based). `GOOGLE get` returns the row, `JAVASCRIPT` its `return` value, `LOGIC` the new list, `OPEN_AI` `response` (or the object fields), `WEB_SCRAPER` the page text | ✓ (GOOGLE, JAVASCRIPT, LOGIC) |
| `cookies.<key>` | browser cookie (`SET_COOKIE`) | ✓ |
| `time.now`, `time.today` | current date-time / date in the app date format | ✓ (`time.now` in the quote page) |
| `user.<field>` | signed-in user: `id`, `email`, `first_name`, `last_name`, `role`, `user_groups`, `user_group_names`, custom user fields (by name), users-table columns ([Users and access](../guide/users.md)) | ✓ (`first_name`, custom field `Team`) |
| `content.<key>` | content library text | |
| `custom.<key>` | custom variable (app settings) | |
| `spreadsheets.<data source id>.<cell>` | a cell of a Google Sheet | |
| `block.<id>...` | data of another block on the page | |
| `row_count` | rows of the data source (hidden values) | |
| `windowWidth` | viewport width in pixels | |
| `env.<name>` | app environment variables (webhooks) | |

`inputs.<cell>` and `results.<cell>` exist only inside a QuoteCalculator's submit action ([Quote
calculator](../examples/quote-calculator.md)).

## Filtering by the signed-in user

A hidden filter such as `{"Owner": "{{ user.first_name }}"}` (with the `filters` shorthand) limits a block to the
user's rows (help A/7971258). ✓ on the demo's *My tasks* page: the test user Omar sees only his task. See
[Users and access](../guide/users.md).

## Display conditions

Pages, blocks, form fields, table columns and steps take `displayConditions` / `conditions`: a list of
`{value1, operator, value2}` joined with AND/OR (help A/8328474). Operators (help A/7974066): equals, does not
equal, exists, does not exist, length greater/less than, contains, does not contain, in, not in, is true,
is false, greater/less than, date equals / before / after, and array contains / does not contain / contains any /
contains all. Not verified yet; copy the exact keys from a block saved in the editor.
