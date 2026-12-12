# Block `Column`

`componentId: "Column"` — 12 properties in the editor panel.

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
| `blockHierarchy` | BlockHierarchy |  |  | Configure the blocks inside this Row |
| `verticalAlignment` | SelectToggle | `"flex-start"` |  | Horizontal Alignment · Define how the items align horizontally |
| `horizontalAlignment` | SelectToggle | `"flex-start"` |  | Vertical Alignment · Define how the items align vertically within a column with a specified height. |
| `clickAction` | Action |  |  | Click Action |
| `switchToRow` | SwitchComponent |  |  |  |

## Real examples

```json
{
 "id": 3,
 "gap": 10,
 "label": "Column A",
 "rowSpan": 1,
 "columnSpan": 1,
 "componentId": "Column",
 "layoutParent": 2,
 "backgroundColor": "#F3F5FF",
 "verticalAlignment": "flex-start",
 "fillRemainingSpace": true,
 "horizontalAlignment": "flex-start"
}
```

```json
{
 "id": 6,
 "gap": 10,
 "label": "Column B",
 "rowSpan": 1,
 "columnSpan": 1,
 "componentId": "Column",
 "layoutParent": 2,
 "backgroundColor": "#FFF7E6",
 "verticalAlignment": "flex-start",
 "fillRemainingSpace": true,
 "horizontalAlignment": "flex-start"
}
```
