# Progress log

The log before the public release (2026-12-12) was kept private because it described real apps. Everything it
verified is recorded in `docs/API.md`, `docs/BLOCKS.md`, the guides on the documentation site and the changelog.
New entries go below, newest last, and use only the demo app (35173) or invented data.

## 2026-12-12 — demo app and public release

- Demo app **Frontly MCP Demo** (35173, `frontly-mcp-demo.frontly.ai`), created with `create_app(...,
  copy_data_integrations=True, from_app_id=<an app with Google connected>)`. Sheet tabs Clients, Projects, Tasks,
  Requests, Quote, Quotes imported with `connect_google_sheet`; column types set; `date_format` YYYY-MM-DD HH:mm.
- Pages built by `tools/pages/demo_portal.py`: projects (stats, table, chart), tasks, request (public form with field
  rules), quote (public `QuoteCalculator` saving to Quotes). `check_page` OK on desktop and phone, signed out;
  form empty submit shows 3 required messages; quote 8 pages + online store = 6600 USD as in the sheet; test rows
  deleted.
- **Found:** public pages show no data until the data source has `allow_public_access: true` (tables, stats, charts);
  forms that only create rows and quote calculators work without it. New `set_data_source_options` and a validator
  warning for public pages that read a private data source.
- **Found:** when the first original column holds dates, the `frontly_id` column Frontly inserts inherits the date
  format: id 1 shows as `1899-12-31` and the next row gets a duplicate id. Format column A as a plain number right
  after importing.
- Validator: no "does not hide other columns" warning when a Table lists every column.
