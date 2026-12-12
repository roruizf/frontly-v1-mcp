# Action step `JAVASCRIPT`

JavaScript — Run a custom JavaScript function

Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `javascript` | TextArea |  |  | JavaScript |

## Real examples

```json
{
 "id": 1,
 "type": "JAVASCRIPT",
 "parent": null,
 "javascript": "return 6 * 7;"
}
```
