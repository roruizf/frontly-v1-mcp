# Block `Text`

`componentId: "Text"` — 8 properties in the editor panel.

## Properties

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `text` | DynamicString | `"Enter text here"` |  | Text |
| `fontSize` | Input | `14` |  | Font Size |
| `fontWeight` | Select | `300` | `200`, `300`, `400`, `500`, `600`, `700` | Font Weight |
| `fontColor` | ColorPicker |  |  | Font Color |
| `textAlign` | Select | `"left"` | `left`, `center`, `right` | Text Align |
| `clickAction` | Action |  |  | Click Action · advanced |
| `isMarkdown` | Switch |  |  | Is Markdown · Render text as markdown. Requires the standard Markdown format, which supports bolding and other formatting. |
| `truncate` | Input |  |  | Character Limit |

## Real examples

```json
{
 "id": 2,
 "text": "Local state: {{ localState.counter || 0 }} · list: {{ localState.list }} · cookie: {{ cookies.gallery_demo }}",
 "label": "Local state",
 "rowSpan": 1,
 "fontSize": 16,
 "columnSpan": 4,
 "componentId": "Text",
 "layoutParent": null
}
```

```json
{
 "id": 3,
 "text": "Plain text block, **markdown** on.",
 "label": "Text",
 "rowSpan": 1,
 "fontSize": 16,
 "columnSpan": 1,
 "fontWeight": 400,
 "isMarkdown": true,
 "componentId": "Text",
 "layoutParent": 2,
 "fillRemainingSpace": true
}
```
