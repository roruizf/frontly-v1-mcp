# Block `AIBlock`

`componentId: "AIBlock"` — 7 properties in the editor panel.

## Properties

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `label` | DynamicString | `"Ask anything about your data"` |  | Label |
| `submitButtonText` | DynamicString | `"Submit"` |  | Submit Button Text |
| `spreadsheet` | SpreadsheetSelect |  |  | Select the spreadsheet used to populate this Block with data |
| `maxCharacters` | Input | `5000` |  | Max Context Characters · The maximum number of characters of data to include in the context for the AI. This sets an upper limit for the cost of the request. |
| `excludedColumns` | SpreadsheetColumnMultiSelect |  |  | Excluded Columns · Any columns selected here will always be excluded from the AI prompt, no matter what the user asks. This helps ensure irrelevant, large or unwanted data is not included in the AI prompt and reduces cost. |
| `info` | Button |  |  |  |
| `hiddenFilters` | HiddenFiltersConfig |  |  | needs data source · Filter the initial data that users can access |

## Real examples

```json
{
 "id": 2,
 "label": "AIBlock: ask about projects",
 "rowSpan": 1,
 "columnSpan": 4,
 "componentId": "AIBlock",
 "spreadsheet": 114984,
 "layoutParent": null,
 "maxCharacters": 2000,
 "submitButtonText": "Ask"
}
```
