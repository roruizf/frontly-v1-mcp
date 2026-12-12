# Block `Table`

`componentId: "Table"` — 27 properties in the editor panel.

## Properties

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `label` | DynamicString |  |  | needs data source · advanced · A visual label displayed at the top of most Blocks. Also used for your internal reference. |
| `labelColor` | ColorPicker |  |  | Label Color · advanced |
| `spreadsheet` | SpreadsheetSelect |  |  | Select the spreadsheet used to populate this Block with data |
| `recordClickAction` | Select | `"default"` | `default`, `custom`, `action`, `none` | Record Click Action · needs data source · Determine what to do when a user clicks on a record in a list of data |
| `customRecordClickAction` | Action |  |  | Custom Click Action · shown if `"action"===t.recordClickAction` |
| `detailViewSettings` | DetailViewConfig |  |  | Edit Detail View · needs data source · shown if `["custom","default"].includes(t.recordClickAction)` · Edit the default view displayed when a record is clicked |
| `editConditions` | DisplayConditions |  |  | Allow Editing (Custom Conditions) · advanced · Define custom conditions that must be met in order for the user to be able to edit records |
| `deleteConditions` | DisplayConditions |  |  | Allow Deleting (Custom Conditions) · advanced · Define custom conditions that must be met in order for the user to be able to delete records |
| `createConditions` | DisplayConditions |  |  | Allow Creating (Custom Conditions) · advanced · Define custom conditions that must be met in order for the user to be able to create new records |
| `visibleFilters` | VisibleFiltersConfig |  |  | needs data source · Allow users to filter the visible data with Input fields and Select dropdowns |
| `visibleFiltersTheme` | Select | `"white"` | `white`, `grey` | Color Theme · needs data source |
| `hiddenFilters` | HiddenFiltersConfig |  |  | needs data source · Filter the initial data that users can access |
| `showSearch` | Switch | `true` |  | needs data source · Display a search bar allowing users to easily filter results |
| `hideHeader` | Switch |  |  | needs data source · advanced · Hide the block header entirely so it doesn't take up any space |
| `showCreate` | Switch | `true` |  | Allow Creating Records · needs data source · Display a 'Create' button that lets the user create new rows in the selected spreadsheet |
| `labelSingular` | Input |  |  | Item Label · needs data source · advanced · A label to replace the default 'Record' text in create and edit views. |
| `editModeLabel` | Input |  |  | Edit Label · needs data source · advanced · A label to replace the default 'Record' text in edit views. |
| `createModeLabel` | Input |  |  | Create Label · needs data source · advanced · A label to replace the default 'Record' text in create views. |
| `fetchIfHidden` | Switch | `false` |  | Fetch Data If Hidden · needs data source · advanced · Force this block to fetch it's data from the Google Sheet even if it's hidden. This is useful if you want to use the data in other blocks or if you want to make sure the data is loaded in advance in case you plan to reveal the block conditionally. |
| `columnData` | StaticFields |  |  | needs data source |
| `defaultSortColumn` | SpreadsheetColumnSelect |  |  | Column · needs data source · advanced |
| `defaultSortDirection` | Select | `"asc"` | `asc`, `desc` | Sort Direction · needs data source · advanced |
| `rowHeight` | Select | `"default"` | `default`, `condensed` | Row Height · needs data source · advanced |
| `borderStyle` | Select | `"solid"` | `solid`, `dashed` | Border Style · needs data source · advanced |
| `showAlternatingColors` | Switch | `false` |  | Show Alternating Row Colors · needs data source · advanced |
| `rowActions` | MultiActions |  |  | Row Actions · needs data source |
| `resultsPerPage` | Input | `25` |  | Results Per Page · **required** · needs data source · advanced · Determine how many results show per-page before displaying buttons to navigate between pages of results |

## Real examples

```json
{
 "id": 7,
 "label": "Tasks",
 "rowSpan": 1,
 "customCss": {
  "blockLabel": "font-size: 13px; font-weight: 600; text-transform: uppercase; letter-spacing: .06em; color: #6b7280;",
  "blockContainer": "border-radius: 14px; border: 1px solid #e5e7eb; background: #ffffff; box-shadow: 0 1px 2px rgba(16,24,40,.04), 0 4px 16px rgba(16,24,40,.06); transition: box-shadow .2s ease, transform .2s ease; &:hover { box-shadow: 0 2px 4px rgba(16,24,40…"
 },
 "columnData": {
  "order": [
   "Task",
   "Project",
   "Owner",
   "Status",
   "Due",
   "Hours"
  ],
  "config": {
   "Due": {
    "active": true
   },
   "Task": {
    "active": true
   },
   "Hours": {
    "active": true
   },
   "Owner": {
    "active": true
   },
   "Status": {
    "active": true
   },
   "Project": {
    "active": true
   }
  }
 },
 "columnSpan": 4,
 "showCreate": false,
 "showSearch": true,
 "componentId": "Table",
 "spreadsheet": 114985,
 "layoutParent": null,
 "resultsPerPage": 20,
 "recordClickAction": "default"
}
```

```json
{
 "id": 8,
 "label": "All projects",
 "rowSpan": 1,
 "customCss": {
  "blockLabel": "font-size: 13px; font-weight: 600; text-transform: uppercase; letter-spacing: .06em; color: #6b7280;",
  "blockContainer": "border-radius: 14px; border: 1px solid #e5e7eb; background: #ffffff; box-shadow: 0 1px 2px rgba(16,24,40,.04), 0 4px 16px rgba(16,24,40,.06); transition: box-shadow .2s ease, transform .2s ease; &:hover { box-shadow: 0 2px 4px rgba(16,24,40…"
 },
 "columnData": {
  "order": [
   "Code",
   "Project",
   "Client",
   "Status",
   "Due",
   "Progress"
  ],
  "config": {
   "Due": {
    "label": "Due",
    "active": true
   },
   "Code": {
    "label": "Code",
    "active": true
   },
   "Start": {
    "active": false
   },
   "Budget": {
    "active": false
   },
   "Client": {
    "label": "Client",
    "active": true
   },
   "Status": {
    "label": "Status",
    "active": true
   },
   "Project": {
    "label": "Project",
    "active": true
   },
   "Progress": {
    "label": "Progress (%)",
    "active": true
   }
  }
 },
 "columnSpan": 3,
 "showCreate": false,
 "showSearch": true,
 "componentId": "Table",
 "spreadsheet": 114984,
 "layoutParent": 7,
 "resultsPerPage": 10,
 "recordClickAction": "default",
 "fillRemainingSpace": true
}
```
