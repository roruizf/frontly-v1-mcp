# Block `Image`

`componentId: "Image"` — 7 properties in the editor panel.

## Properties

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `url` | DynamicString | `""` |  | Image URL · **required** |
| `height` | Input |  |  | Height · The height of the image in pixels |
| `showEmptyPlaceholder` | Switch | `true` |  | Show Empty Placeholder · If there's no valid image URL, show a generic placeholder image |
| `borderRadius` | PaddingConfig |  |  | Border Radius · The border radius of the image in pixels (to create a curved edge) |
| `objectFit` | Select | `"cover"` | `contain`, `cover`, `fill` | Image Fit · Determine how the image fits within the frame |
| `objectPosition` | Select | `"cover"` | `top`, `center`, `bottom`, `right`, `left` | Image Position · Determine how the image fits within the frame |
| `clickAction` | Action |  |  |  |

## Real examples

```json
{
 "id": 9,
 "url": "https://images.unsplash.com/photo-1497366216548-37526070297c",
 "label": "Image",
 "height": 220,
 "rowSpan": 1,
 "objectFit": "cover",
 "columnSpan": 1,
 "componentId": "Image",
 "borderRadius": 8,
 "layoutParent": 8,
 "fillRemainingSpace": true
}
```
