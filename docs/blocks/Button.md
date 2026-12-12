# Block `Button`

`componentId: "Button"` — 10 properties in the editor panel.

## Properties

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `text` | DynamicString | `"New Button"` |  | Text |
| `buttonColor` | ColorPicker | `""` |  | Background Color |
| `clickAction` | Action |  |  | Click Action |
| `fontColor` | ColorPicker | `""` |  | Font Color |
| `fontSize` | Select | `"14"` | `14`, `16`, `18`, `20`, `24`, `28` | Font Size |
| `fontWeight` | Select | `"500"` | `500`, `600` | Font Weight |
| `icon` | IconBrowser |  |  | Icon |
| `flippedIcon` | Switch |  |  | Flip Icon Position |
| `borderRadius` | Input |  |  | Border Radius · The border radius of the image in pixels (to create a curved edge) |
| `type` | Select | `"primary"` | `primary`, `secondary` | Type · shown if `!(0,ru.isNil)(t.type)&&"primary"!==t.type` |

## Real examples

```json
{
 "id": 5,
 "icon": "FiArrowRight",
 "text": "Primary button",
 "type": "primary",
 "label": "Button",
 "rowSpan": 1,
 "columnSpan": 1,
 "clickAction": 2,
 "componentId": "Button",
 "layoutParent": 2,
 "fillRemainingSpace": true
}
```

```json
{
 "id": 56,
 "text": "Set input values (FORM_VALUES)",
 "type": "secondary",
 "rowSpan": 1,
 "columnSpan": 1,
 "clickAction": 2,
 "componentId": "Button",
 "layoutParent": 54,
 "fillRemainingSpace": true
}
```
