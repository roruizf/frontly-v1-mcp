# Block `Timeline`

`componentId: "Timeline"` — 9 properties in the editor panel.

## Properties

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `label` | DynamicString |  |  | needs data source · advanced · A visual label displayed at the top of most Blocks. Also used for your internal reference. |
| `labelColor` | ColorPicker |  |  | Label Color · advanced |
| `spreadsheet` | SpreadsheetSelect |  |  | Select the spreadsheet used to populate this Block with data |
| `leftContent` | SpreadsheetColumnSelect |  |  | Left Content · needs data source · The spreadsheet column to use for left side content |
| `rightContent` | SpreadsheetColumnSelect |  |  | Right Content · needs data source · The spreadsheet column to use for right side content |
| `sortingColumn` | SpreadsheetColumnSelect |  |  | Sorting Column · needs data source |
| `sortingDirection` | Select | `"asc"` | `asc`, `desc` | Sorting Direction · needs data source |
| `visibleFilters` | VisibleFiltersConfig |  |  | needs data source · Allow users to filter the visible data with Input fields and Select dropdowns |
| `hiddenFilters` | HiddenFiltersConfig |  |  | needs data source · Filter the initial data that users can access |

## Real examples

```json
{
 "id": 6,
 "label": "Timeline",
 "rowSpan": 1,
 "columnSpan": 1,
 "componentId": "Timeline",
 "leftContent": "Start",
 "spreadsheet": 114984,
 "layoutParent": 5,
 "rightContent": "Project",
 "sortingColumn": "Start",
 "sortingDirection": "asc",
 "fillRemainingSpace": true
}
```
