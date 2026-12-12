# Example prompts

Claude does better with a clear goal, the app id, and the rules spelled out. Copy and adapt.

**Start of a session**

> Use the frontly-v1 tools on app 12345 only. Back up all apps first. Read the app and its data sources before
> proposing anything. Never edit an existing page: create or duplicate one. Always dry run and show me the diff
> before saving.

**Redesign a page safely**

> Read the page "Projects". Create a new page `projects-v2` (don't touch the original) with: a title and a short
> introduction, a row of KPIs (active projects, planned, clients, budget in progress), the projects table next to a
> doughnut chart of budget by client, and a form to add a project. Validate, save, apply the slate-pro theme and send me a screenshot.

**A page from a data source**

> Create a page "Clients" with a KPI row (total clients, new this month), a searchable table of the Clients data
> source showing only name, company, e-mail and status, and a create form. Check block_reference for every block
> type before writing it. Use modern-light.

**Kanban and calendar**

> On a new page, show Projects as a Kanban grouped by `status`, and below it a Calendar of visits using
> `visit_date`. Check block_reference("Kanban") and block_reference("Calendar") first.

**A small change**

> On page 4567, rename the "Projects" table to "Active projects" and hide the `notes` column. Dry run first.

**A public quote calculator**

> My pricing sheet is "<name>" in Drive. Copy it (don't touch the original), connect the copy to a new public app,
> and build a quote page: inputs <…>, results <…>, save each quote with the visitor's name, company, e-mail and
> phone in a Leads tab. Test a quote, check it on a phone, and tell me what you could not do.

**Users and access**

> In app 12345, create the user groups Team and Managers. Build a Clients section (list, detail, form) with
> scaffold_crud that only Managers can open, with delete allowed. Create a test user in each group with an
> `@example.com` address, and check the pages signed in as each one: the Team user must not see the clients.

**Who can see and change what**

> On the Tasks page, show only the tasks whose Owner is the signed-in user, show the "Design note" text only when
> `{{ user.Team }}` is Design, and make the detail view read-only for everyone else. Validate and tell me anything
> that is still open to signed-out visitors.

**Undo**

> The last change on page 4567 broke the layout. Roll it back.

## Tips

- Ask for **screenshots on desktop and phone** before you call a page done.
- Ask Claude to **list what it could not do** at the end: missing permissions, decisions it needs from you.
- If you build from a spreadsheet, tell Claude which cells are **inputs** and which are **results**, or ask it to
  find out and confirm with you first.
