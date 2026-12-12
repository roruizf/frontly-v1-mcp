# Themes and design

## Apply a theme

```text
list_themes()
apply_theme(app_id, page_id, "modern-light", dry_run=False)
```

Or pass `theme="…"` to `compose_page`. A theme sets the page background and spacing, a page-wide stylesheet
(fonts, headings, text) and the look of each block type (cards, labels, buttons, KPI cards). Your own block CSS is
kept unless you pass `overwrite=True`. `apply_app_styling=True` also changes the app-wide styling and primary
color, which affects every page: ask the app owner first.

| Theme | Look |
|---|---|
| `modern-light` | light, Inter font, indigo accent, rounded cards with soft shadows |
| `slate-pro` | sober and professional: Inter font, slate text, teal accent, flat cards with crisp borders; good for calculation tools |

A theme is a JSON file in `themes/`: copy one and change the colors to make your own. Media queries work in
`page_root` and `page_css`, so you can tighten spacing on phones.

## Mobile

Frontly pages are responsive: rows stack and the navigation becomes a menu on a phone. Check every page at phone
width before you publish it; long forms and wide tables are the usual problems.

## Check the result on screen

`screenshot(page_id, app_id=…, width=390)` opens the live page as you (the editor's *View live page* link) and returns an image (`width=1440` for desktop, `390` for a phone).
From the CLI: `frontly screenshot <page id> -o out.png --width 390` for a phone-sized view. Google Sheets data can
take 20–30 seconds to load the first time; increase `--wait` if blocks look empty.
