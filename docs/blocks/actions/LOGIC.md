# Action step `LOGIC`

Logic — Choose from a variety of data manipulations and logic operations

Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `operation` | Select | `"page"` | `addToCommaSeparatedString`, `removeFromCommaSeparatedString` | Operation |

## Real examples

```json
{
 "id": 1,
 "list": "{{ localState.list }}",
 "type": "LOGIC",
 "value": "item",
 "parent": null,
 "operation": "addToCommaSeparatedString",
 "uniqueValues": false
}
```
