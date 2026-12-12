# Action step `WEB_SCRAPER`

Web Scraper — Scrape a website for it's text content

Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `url` | DynamicString |  |  | URL |

## Real examples

```json
{
 "id": 1,
 "url": "https://example.com",
 "type": "WEB_SCRAPER",
 "parent": null
}
```
