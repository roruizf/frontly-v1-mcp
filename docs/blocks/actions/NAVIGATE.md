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

```json
{
 "id": 1,
 "page": 100865,
 "type": "NAVIGATE",
 "parent": null,
 "urlParams": [
  {
   "key": "from",
   "value": "gallery"
  }
 ],
 "destination": "page"
}
```

```json
{
 "id": 1,
 "type": "NAVIGATE",
 "parent": null,
 "destination": "url",
 "externalLink": "https://example.com",
 "openNewWindow": true
}
```
