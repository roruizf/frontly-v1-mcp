# Action step `NAVIGATE`

Navigate To Page — Send the user to another page

Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `destination` | SelectToggle | `"page"` |  | Destination |
| `page` | PageSelect |  |  | Page · shown if `"page"===(0,ru.get)(t,"destination","page")` |
| `form` | FormSelect |  |  | Form · shown if `"form"===(0,ru.get)(t,"destination","page")` |
| `externalLink` | DynamicString |  |  | External Link · shown if `"externalLink"===t.page\|\|"url"===t.destination` · Send a user to a page outside of your app |
| `openNewWindow` | Switch |  |  | Open New Window |
| `urlParams` | DataGrid |  |  | URL Params |

## Real examples

_No example in the demo app yet._
