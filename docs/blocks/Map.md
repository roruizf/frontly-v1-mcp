# Block `Map`

`componentId: "Map"` — 23 properties in the editor panel.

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
| `latitude` | SpreadsheetColumnSelect |  |  | Latitude · needs data source |
| `longitude` | SpreadsheetColumnSelect |  |  | Longitude · needs data source |
| `height` | Input | `400` |  | Height · needs data source · The height of the map in pixels |
| `borderRadius` | Input |  |  | Border Radius · The border radius of the image in pixels (to create a curved edge) |

## Real examples

```json
{
 "id": 10,
 "label": "Map (needs latitude/longitude columns)",
 "height": 300,
 "rowSpan": 1,
 "columnSpan": 1,
 "showCreate": false,
 "componentId": "Map",
 "spreadsheet": 114983,
 "layoutParent": 8,
 "recordClickAction": "none",
 "fillRemainingSpace": true
}
```
