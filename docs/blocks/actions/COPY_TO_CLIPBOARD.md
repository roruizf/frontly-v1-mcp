# Action step `COPY_TO_CLIPBOARD`

Copy to Clipboard — Copy text to clipboard

Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `value` | DynamicString |  |  | Value |

## Real examples

```json
{
 "id": 1,
 "type": "COPY_TO_CLIPBOARD",
 "value": "Copied from the gallery",
 "parent": null
}
```
