# Block `Grid`

`componentId: "Grid"` — 35 properties in the editor panel.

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
| `fields` | DynamicFields |  |  | Grid Card Fields · needs data source · Add multiple text fields to display on the grid card |
| `image` | SpreadsheetColumnSelect |  |  | Image · needs data source · The spreadsheet column to use for the card image (optional) |
| `imageFillCard` | Switch |  |  | Image Fills Card Width · needs data source |
| `imageHeight` | Select | `"150px"` | `50px`, `100px`, `150px`, `200px`, `250px`, `300px` | Image Height · needs data source |
| `objectFit` | Select | `"cover"` | `cover`, `contain`, `fill` | Image Fit · needs data source · Determine how your images are sized within the card. You can set them to stretch or fill the card, or to fit inside the card with blank space around them. |
| `gridMode` | Select | `"dynamic"` | `dynamic`, `static` | Resize · needs data source · Determine whether your grid items should flex in size to fit the screen (dynamic) or stay a fixed size (static) |
| `cardWidth` | Select | `"220px"` | `150px`, `220px`, `250px`, `300px`, `350px`, `400px` | Card Width · needs data source |
| `resultsPerPage` | Input | `25` |  | Results Per Page · **required** · needs data source · advanced · Determine how many results show per-page before displaying buttons to navigate between pages of results |
| `badge` | SpreadsheetColumnSelect |  |  | Badge · needs data source · The spreadsheet column to use for badges on the card (optional) |
| `splitBadge` | Switch | `false` |  | Split Badges · needs data source · Should split the badges by `,`? |
| `backgroundColor` | ColorPicker |  |  | Add background color on the kanban item card |
| `badgeColors` | DataGrid |  |  | Badge Colors · needs data source · shown if `!!t.badge` · Define custom colors for your badges |
| `gridColumns` | Input | `2` |  | Card Grid Columns · needs data source · The number of columns to display on the card grid |
| `customBadgeColors` | MultiForm |  |  | Custom Colors |
| `sortingColumn` | SpreadsheetColumnSelect |  |  | Column · needs data source · advanced |
| `sortingDirection` | Select | `"asc"` | `asc`, `desc` | Sort Direction · needs data source · advanced |

## Real examples

```json
{
 "id": 2,
 "badge": "Status",
 "label": "Grid",
 "fields": [
  {
   "id": 1,
   "key": "Project",
   "fontStyle": "headingMd"
  },
  {
   "id": 2,
   "key": "Client",
   "label": "Client",
   "fontStyle": "bodyMd"
  },
  {
   "id": 3,
   "key": "Due",
   "label": "Due",
   "fontStyle": "bodySm"
  }
 ],
 "rowSpan": 1,
 "gridMode": "dynamic",
 "cardWidth": "250px",
 "columnSpan": 4,
 "showCreate": false,
 "componentId": "Grid",
 "spreadsheet": 114984,
 "layoutParent": null,
 "resultsPerPage": 6,
 "recordClickAction": "none"
}
```
