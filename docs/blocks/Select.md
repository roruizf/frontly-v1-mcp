# Block `Select`

`componentId: "Select"` — 10 properties in the editor panel.

## Properties

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `key` | Input |  |  | Field ID · This ID is used to reference the field in the submit action form variable |
| `fontSize` | Input | `14` |  | Font Size |
| `fontWeight` | Select | `300` | `200`, `300`, `400`, `500`, `600`, `700` | Font Weight |
| `fontColor` | ColorPicker |  |  | Font Color |
| `padding` | PaddingConfig |  |  | Padding · The spacing inside the input field |
| `options` | DataGrid |  |  | Options · Define the options to appear in your select dropdown. |
| `showSearch` | Switch | `true` |  | Allow Search · Filter the options base on the input value |
| `selectText` | DynamicString | `""` |  | Select Text · Override the default 'Select' text for when no value is selected |
| `defaultValue` | DynamicString | `""` |  | Default Value · Enter a default value for this field |
| `validation` | FormValidationSimple |  |  | Validation |

## Real examples

```json
{
 "id": 51,
 "key": "service",
 "label": "Select",
 "options": [
  {
   "label": "Website",
   "value": "Website"
  },
  {
   "label": "Online store",
   "value": "Online store"
  },
  {
   "label": "Branding",
   "value": "Branding"
  }
 ],
 "rowSpan": 1,
 "columnSpan": 1,
 "selectText": "Choose a service",
 "componentId": "Select",
 "layoutParent": 2,
 "fillRemainingSpace": true
}
```
