# Block `Input`

`componentId: "Input"` — 10 properties in the editor panel.

## Properties

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `key` | Input |  |  | Field ID · This ID is used to reference the field in the submit action form variable |
| `fontSize` | Input | `14` |  | Font Size |
| `fontWeight` | Select | `300` | `200`, `300`, `400`, `500`, `600`, `700` | Font Weight |
| `fontColor` | ColorPicker |  |  | Font Color |
| `padding` | PaddingConfig |  |  | Padding · The spacing inside the input field |
| `textAlign` | Select | `"left"` | `left`, `center`, `right` | Text Align |
| `placeholder` | DynamicString | `""` |  | Placeholder · Display a placeholder for this field |
| `defaultValue` | DynamicString | `""` |  | Default Value · Enter a default value for this field |
| `disabled` | Switch | `false` |  | Disabled |
| `validation` | FormValidationSimple |  |  | Validation |

## Real examples

```json
{
 "id": 50,
 "key": "city",
 "label": "Input",
 "rowSpan": 1,
 "columnSpan": 1,
 "componentId": "Input",
 "placeholder": "City",
 "layoutParent": 2,
 "fillRemainingSpace": true
}
```
