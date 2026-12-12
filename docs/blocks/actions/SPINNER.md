# Action step `SPINNER`

Spinner — Show a loading spinner

Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `action` | Select |  | `show`, `hide` | Action |
| `text` | DynamicString |  |  | Text · shown if `"show"===(0,ru.get)(t,"action","show")` |

## Real examples

```json
{
 "id": 1,
 "text": "Waiting 2 s",
 "type": "SPINNER",
 "action": "show",
 "parent": null
}
```

```json
{
 "id": 3,
 "type": "SPINNER",
 "action": "hide",
 "parent": 2
}
```
