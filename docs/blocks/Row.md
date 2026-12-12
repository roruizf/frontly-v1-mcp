# Block `Row`

`componentId: "Row"` — 13 properties in the editor panel.

## Properties

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `label` | Input |  |  | Reference Label · An internal label for your own reference only. |
| `gap` | Input | `20` |  | Item Spacing · The space between the items in the row |
| `backgroundImage` | DynamicString |  |  | Background Image |
| `backgroundSize` | Select | `"cover"` | `cover`, `contain` | Background Size · shown if `t.showBackground` |
| `backgroundPosition` | Select | `"center"` | `center`, `top`, `bottom`, `left`, `right` | Background Position · shown if `t.showBackground` |
| `showOverlay` | Switch | `false` |  | Show Overlay · needs data source · advanced · shown if `t.showBackground` |
| `overlayColor` | ColorPicker |  |  | Overlay Color · advanced · shown if `t.showBackground&&t.showOverlay` |
| `flexWrap` | Switch | `false` |  | Allow Row Wrapping · Allow the row to wrap onto multiple lines to be responsive on different screen sizes |
| `blockHierarchy` | BlockHierarchy |  |  | Configure the blocks inside this Row |
| `horizontalAlignment` | SelectToggle | `"flex-start"` |  | Horizontal Alignment · Define how the items align horizontally |
| `verticalAlignment` | SelectToggle | `"flex-start"` |  | Vertical Alignment · Define how the items align vertically. Note: This only matters if your items have different heights. |
| `clickAction` | Action |  |  | Click Action |
| `switchToColumn` | SwitchComponent |  |  |  |

## Real examples

```json
{
 "id": 2,
 "gap": 20,
 "label": "Row with two columns",
 "rowSpan": 1,
 "flexWrap": false,
 "columnSpan": 4,
 "componentId": "Row",
 "layoutParent": null,
 "verticalAlignment": "flex-start",
 "horizontalAlignment": "flex-start"
}
```

```json
{
 "id": 5,
 "gap": 20,
 "label": "Timeline and detail",
 "rowSpan": 1,
 "flexWrap": false,
 "columnSpan": 4,
 "componentId": "Row",
 "layoutParent": null,
 "verticalAlignment": "flex-start",
 "horizontalAlignment": "flex-start"
}
```
