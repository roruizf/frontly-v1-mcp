# Action step `LOCAL_STATE`

Update Local State — Set local state values for dynamic rendering

Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `clear` | Switch |  |  | Clear · Clear the entire current local state |
| `values` | KeyValuePairs |  |  | Values · shown if `!t.clear` |

## Real examples

```json
{
 "id": 1,
 "type": "LOCAL_STATE",
 "parent": null,
 "values": [
  {
   "id": 1,
   "key": "counter",
   "value": "{{ localState.counter.increment.1 }}"
  }
 ]
}
```

```json
{
 "id": 2,
 "type": "LOCAL_STATE",
 "parent": 1,
 "values": [
  {
   "id": 1,
   "key": "list",
   "value": "{{ step.1 }}"
  }
 ]
}
```
