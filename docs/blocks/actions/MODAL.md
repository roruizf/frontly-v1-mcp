# Action step `MODAL`

Modal — Show or hide a modal

Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `modalStyle` | Select | `"modal"` | `drawer`, `modal` | Style |
| `label` | Input |  |  | Label |
| `action` | Select | `"show"` | `show`, `hide` | Action |
| `blockId` | Select |  |  | Custom Block · shown if `"show"===(0,ru.get)(t,"action","show")` · Select the custom block to populate the modal with content |

## Real examples

```json
{
 "id": 1,
 "type": "MODAL",
 "label": "Gallery modal",
 "action": "show",
 "parent": null,
 "blockId": 9959,
 "modalStyle": "modal"
}
```
