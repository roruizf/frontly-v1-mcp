# Action step `TIME_DELAY`

Time Delay — Wait a specified amount of time before continuing

Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `seconds` | Input | `1` |  | Seconds |

## Real examples

```json
{
 "id": 2,
 "type": "TIME_DELAY",
 "parent": 1,
 "seconds": 2
}
```
