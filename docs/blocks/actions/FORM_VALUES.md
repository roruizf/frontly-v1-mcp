# Action step `FORM_VALUES`

Set Form Values — Set the values of a form

Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `clear` | Switch |  |  | Clear · Clear all current form values |
| `blocks` | MultiSelect |  |  | Blocks · shown if `!t.clear` |
| `values` | KeyValuePairs |  |  | Values · shown if `!t.clear` |

## Real examples

```json
{
 "id": 1,
 "type": "FORM_VALUES",
 "blocks": [
  50
 ],
 "parent": null,
 "values": [
  {
   "id": 1,
   "key": "city",
   "value": "Valparaiso"
  }
 ]
}
```
