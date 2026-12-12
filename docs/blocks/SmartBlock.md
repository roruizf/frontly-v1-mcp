# Block `SmartBlock`

`componentId: "SmartBlock"` — 4 properties in the editor panel.

## Properties

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `label` | DynamicString | `"Ask anything about your data"` |  | Label |
| `submitButtonText` | DynamicString | `"Submit"` |  | Submit Button Text |
| `spreadsheet` | SpreadsheetSelect |  |  | Select the spreadsheet used to populate this Block with data |
| `hiddenFilters` | HiddenFiltersConfig |  |  | needs data source · Filter the initial data that users can access |

## Real examples

```json
{
 "id": 3,
 "label": "SmartBlock: ask about tasks",
 "rowSpan": 1,
 "columnSpan": 4,
 "componentId": "SmartBlock",
 "spreadsheet": 114985,
 "layoutParent": null,
 "submitButtonText": "Ask"
}
```
