# Action step `FORM_VALIDATION`

Form Validation — Run validation on a custom form

Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `showFieldErrors` | Switch |  |  | Show Field Errors |

## Real examples

```json
{
 "id": 1,
 "type": "FORM_VALIDATION",
 "parent": null,
 "showFieldErrors": true
}
```
