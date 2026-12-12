# Block `Calendar`

`componentId: "Calendar"` — 35 properties in the editor panel.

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
| `fields` | DynamicFields |  |  | needs data source · Add multiple text fields to display on the calendar event card |
| `eventColorColumn` | SpreadsheetColumnSelect |  |  | Event Color Column · needs data source · The spreadsheet column to use for the event color matching |
| `eventColors` | MultiColorPicker |  |  | Event Colors · needs data source · Define custom colors for your event types |
| `eventCardColor` | ColorPicker |  |  | Restricted Date Color · needs data source · shown if `t.isPreventPastEvents` · Set the color for restricted date |
| `eventBadgeStyle` | Select | `"minimal"` | `minimal`, `badge` | Event Badge Style · needs data source · Adjust the style of your event badge |
| `eventLabel` | SpreadsheetColumnSelect |  |  | Event Label · needs data source · The spreadsheet column to use for the calendar event label |
| `startDate` | SpreadsheetColumnSelect |  |  | Start Date · needs data source · The spreadsheet column containing your event start date |
| `endDate` | SpreadsheetColumnSelect |  |  | End Date · needs data source · The spreadsheet column containing your event end date |
| `weekStart` | Select | `"sunday"` | `sunday`, `monday` | Week Starts · needs data source · Select the day to define the start of the week in your calendar |
| `isPreventPastEvents` | Switch | `true` |  | Prevent Past Events · needs data source · When enabled, users can't create events for past dates. When disabled, appointments can be scheduled for past dates |
| `showDateOnCard` | Switch | `true` |  | Show Date On Card · needs data source · Show the start date and end date (if set) on the event card |
| `badge` | SpreadsheetColumnSelect |  |  | Badge · needs data source · The spreadsheet column to use for badges on the card (optional) |
| `splitBadge` | Switch | `false` |  | Split Badges · needs data source · Should split the badges by `,`? |
| `backgroundColor` | ColorPicker |  |  | Add background color on the kanban item card |
| `badgeColors` | DataGrid |  |  | Badge Colors · needs data source · shown if `!!t.badge` · Define custom colors for your badges |
| `gridColumns` | Input | `2` |  | Card Grid Columns · needs data source · The number of columns to display on the card grid |

## Real examples

```json
{
 "id": 4,
 "label": "Calendar",
 "endDate": "Due",
 "rowSpan": 1,
 "startDate": "Start",
 "weekStart": "monday",
 "columnSpan": 4,
 "eventLabel": "Project",
 "showCreate": false,
 "componentId": "Calendar",
 "spreadsheet": 114984,
 "layoutParent": null,
 "recordClickAction": "none",
 "isPreventPastEvents": false
}
```
