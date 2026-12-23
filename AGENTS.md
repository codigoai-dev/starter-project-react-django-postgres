# react-django-postgres: agent guide

React (TypeScript, built with Vite) + Django (Python 3.12+) + PostgreSQL.

Add the code and dependencies the requested workflow needs. Inspect the relevant modules first. Reuse shared design primitives and module wiring. Choose a theme, authentication and optional modules when the project calls for them.

## Architecture contract

- `app/`: wiring only.
- `core/`: what the product can't work without, plus shared plumbing. Works on its own.
- `features/<name>/`: optional modules that use core and plug into its slots. List only feature dependencies in `requires`.
- Core never imports from `features/` or `app/`. Its only permitted generated import is `Slot` from `generated/slots`.
- Core and features share one shape (see Feature folder); create only what you need.
- Before building, state the core/feature split. When reviewing, judge against these rules.

## Security baseline

Apply security as you build. Decide who may use each route or action and what data it may read or change. Match additional controls to the app's data and exposure.

- Validate request data on the server, including route parameters, headers you rely on and uploads. Use the validated fields to build database queries and return only the data the caller may see. Escape untrusted output and sanitize user HTML if you render it.
- Enforce permission and record ownership on every restricted server request. Deny access unless the policy allows it. Use the app's authentication requirements to choose a sign-in approach. Add public registration only when the project needs it.
- Keep secrets out of Git, logs and client code. Use least-privilege credentials and preserve the stack's request protections. Apply CSRF protection to cookie-authenticated writes and abuse limits to public forms and sign-in where relevant.
- Test invalid input and verify that unauthenticated or unauthorized requests cannot read or change restricted records. Verify protections in the deployment configuration before launch. Structural checks cover module boundaries. Use runtime tests and review for security behavior. See [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/).

### Stack-specific guidance

Validate form or JSON input in the Django handler. Use ORM queries scoped to the authorized records and retain CSRF protection for cookie-authenticated writes. Configure `ALLOWED_HOSTS` for the deployment.

## 1. Decide
- **Read first:** `README.md`, `core/manifest.json` and any `features/*/manifest.json`.
- **Reuse first.** Search the owning module and shared core for existing components, styles, routes, and helpers. Reuse or extend an existing implementation when its behavior fits. For UI, reuse components when their behavior and accessibility fit. Share button and input styles, variants, and design tokens while preserving each element’s HTML semantics, keyboard behavior, and focus states. Update shared styles in the component or theme.
- **Clear request:** build. State any assumptions in one line.
- **Unknown what to build:** ask one open question ("What do you want to build? Include anything you've decided; skip what you don't know") and nothing else.
- **Thin or unsure:** reply with a short plan (what you understood, the look, pages in one line each) ending "Say go, or tell me what to change."
- Ask only what users see and feel, never how to build it. Never send a list of questions.
- **Sort the project** (a shop: home, products, cart and checkout are core; each payment method and reviews are
  features; checkout offers a `checkout.payment` slot). Never an "essential feature".

## 2. Set up
- `npm install`, then `npm run setup` (creates `.venv` and installs `requirements.txt`).
- **Database:** copy `.env.example` to `.env` (if missing) and set `DATABASE_URL`. No PostgreSQL available: tell the user (`README.md` has setup options); don't install it unasked.
- **Site:** set `name`, `description`, `url` in `core/site.json`. Use `"mode": "private"` to set the indexing policy for private tools. Enforce access on the server.

## 3. Build
Build the essential workflow in core and add optional modules as needed. Start with the contract the workflow depends on, then build only the data, handlers and UI it needs.

```bash
npm run new -- core home --path /             # core page: the home page
npm run new -- core products products         # core page /products (core is created the same way as a feature)
npm run new -- pay_card --slot checkout.payment   # feature that fills a slot a core page offers
npm run new -- docs docs                      # feature with a public page /docs, in the menu
npm run new -- tracker board --app            # app page /board (sidebar, never indexed)
npm run new -- docs article --path '/docs/[slug]'
npm run new -- reports reports --app --requires tracker        # depends on tracker
npm run new -- comments --slot task.aside --requires tracker   # shows on another feature's page
npm run new -- tracker --api /api/tasks       # API route
npm run new -- core orders orders --data      # page with a server loader
npm run new -- core --models                  # database models for a module
npm run manage -- makemigrations core         # after changing its models
npm run migrate                               # applies migrations
npm run dev
```

### Core
Same shape as a feature. Its pages and APIs use the same manifest and
`npm run new -- core ...`. Core is always on and can't be removed or replaced.

### Feature folder
```
features/<f>/
├── manifest.json
├── icon.svg, public/         # optional; public/x.png is served at /gen/<f>/x.png
├── content/                  # fixed text and data as .ts (plans, docs copy), imported by pages
├── frontend/pages/ components/ styles/<f>.css
└── backend/loaders/*.py, api/*.py, lib/, models.py, migrations/, apps.py, __init__.py
```
- Feature folder names use underscores (`pay_card`); URLs use hyphens.
- `apps.py`, `models.py`, `migrations/`: made by `--models`; the Django app label is the folder name. Sample data is a
  data migration (`makemigrations <f> --empty`, then `RunPython`).
- `lib/`: plain logic (validation, calculations). Tests beside the code: `*.test.ts` and `*_test.py` (unittest); `npm test`.

### Manifest
The build creates routes, menu links, icons and slot content from it. `npm run new` writes it.

```json
{ "id": "reports", "enabled": true, "requires": ["tracker"],
  "pages": [{ "path": "/reports", "label": "Reports", "area": "app", "component": "ReportsPage",
              "title": "Reports", "loader": "reports", "nav": 30, "icon": "icon.svg" }],
  "slots": [{ "name": "task.aside", "component": "TaskTime", "order": 20 }],
  "api": [{ "path": "/api/reports", "handler": "reports" }] }
```

- `title`, `description`: the page's search and tab text, set by the server.
- `component`: a file in `frontend/pages/` (pages) or `frontend/components/` (slots).
- `loader`: a file in `backend/loaders/` that returns the page's data.
- `handler`: a file in `backend/api/` exporting `GET`, `POST`, …. API paths start with `/api/`.
- `area`: `public` or `app`. `nav`: menu order (omit to hide). `indexable`: true by default for public.
- `icon`: a plain SVG using `currentColor`.
- Unknown fields fail the build. To add one, also write what reads it (`scripts/registry.mjs`, then where it shows).

### Slots
A named spot that any number of features fill. Offer one where others are likely to add things:

```tsx
import { Slot } from '../../../generated/slots';
<Slot name="task.aside" taskId={task.id} />
```

- Built in: `site.header`, `site.footer` (public pages), `site.head` (tags and scripts only; never title, description or canonical; built once, so it shows with `npm start`, not in dev).
- Slot parts render in the browser (and at build time on prebuilt pages): they get props from the page, or fetch their own API.

### Using another feature
Only when yours can't work without it, or uses its data.
- List it in `requires`. One way only; no cycles.
- Import only its package, which exports just what is needed:
  `features/tracker/backend/__init__.py` → `def list_tasks(): from .models import Task ...`
  `from features.tracker.backend import list_tasks`
- Never import or query its models. A relation by name is fine: `models.ForeignKey("tracker.Task", ...)`.

### Code
- A page (`frontend/pages/`) is a React component given `{ data, params, user }` (type `PageProps` in `core/frontend/page`).
- Public pages without a loader or `[param]` are turned into HTML at build time: no `window` or random values in render.
  Pages with a loader get their title from the server, but their content is drawn in the browser. If search traffic to
  database content matters a lot, tell the user.
- A loader: `def load(context: Context)` (`core.backend.http`). Its result is sent to the browser as JSON: return only
  what the page may show (plain dicts, not model objects: use `.values(...)`). Add `"_meta": {"title", "description"}`
  to set them from the data. Not found or not allowed: `raise PageError(404)` (or 401, 403).
- An API file defines `GET`, `POST`, … as `def GET(request, **params)`; return a dict or list, or a Django response.
  Validate every input (Django forms work well). A body is `request.POST` (form) or `json.loads(request.body)`.
  After a plain `<form>` post, `return HttpResponseRedirect(url, status=303)`.
- Data: Django's ORM. Use `transaction.atomic()` for several writes.
- Use absolute imports (`from core.backend...`). Frontend never imports backend code.
- `core/site.json` reaches the browser: no secrets.
- Layouts are already applied; pages render content only, with no `<main>`, menu or footer.
  - Public: `a.skip`, `header.bar > nav > a.brand + links`, `main#content.page` (64rem; override for full width), `footer.bar.foot`.
  - App: `div.app > aside.side > nav > a.brand + links`, `main.work`. `base.css` covers layout, focus, `.form .row .table`.
- Links are plain `<a href>`; `app/frontend/Router.tsx` swaps the page and keeps the menu and footer.

### Outside features
| What | Where |
| --- | --- |
| Components used by several features | `core/frontend/components/` |
| Shared colors, type, basics | `core/frontend/styles/theme.css` |
| Menu, footer, sidebar markup | `core/frontend/shell/` |
| Home page | Delete `welcome.html` (the bare-project manual), then `npm run new -- core home --path /`; offer slots there |
| Sitemap URLs for `[slug]` pages | `extra` in `app/backend/sitemap.py` |
| Signed-in user (`user` in pages and loaders) | `app/backend/session.py`, calling your login feature |
| Error pages (404, 401, 403, 500) | Messages in `app/frontend/App.tsx`, markup in `core/frontend/shell/ErrorPage.tsx`. Style `.error-page` and `.error-code` in `theme.css`. Keep messages fixed; never show error details |

## 4. Rules
- **Isolation:** a feature edits only `features/<f>/`; core work stays in `core/`. Never edit `generated/` or `(gen)/` folders.
- **Public pages (SEO):** unique title and description, canonical, sitemap, crawlable links, fast. Content that must be
  searchable goes on a page without a loader (built into HTML); loader content is drawn in the browser (see Code).
- **All pages:** one `<h1>`, ordered headings, semantic elements, labels, alt text, keyboard use, contrast, phones.
- **Login** (when the workflow requires it): build `accounts` with Django's `django.contrib.auth`. Enable
  `contenttypes`, `sessions` and their middleware, plus `CsrfViewMiddleware`, in `app/backend/settings.py`, and send the
  CSRF token with posts. Set `SECRET_KEY`. Export a `require_user()` from its
  `backend/__init__.py`; features call it in every protected loader and API, and list `accounts` in `requires`.
- Free by default: no paid or third-party service or script unless asked. No unneeded dependencies. Delete what you don't use.

## 5. Design
The starter has no look of its own, on purpose. Design one for this product; aim for a polished commercial product:
- A clear direction with its own palette, type scale, spacing, depth and accent. Light, dark or both.
- Strong hierarchy: marketing pages need a real hero and varied sections; app screens need density and clear states.
- Style hover, focus, active, empty, loading and error states. No raw browser controls.
- Free system or self-hosted fonts; no UI library unless asked.

## 6. Done when
- Review the diff for duplicated behavior and styles. Keep feature-specific code with its owner and extract shared code when multiple callers need the same behavior.
- `npm run build` and `npm test` pass. Show the result with `npm start` (minified), not the dev server.
- You ran it, loaded every page with no console or server errors, and checked desktop and phone width.
- `welcome.html` is deleted (the home page replaces it), unless the user wants to keep the manual.
- `README.md` is updated, and the user has the link and the run command.

## Only when asked
- **Turn a feature off:** `"enabled": false`. Its pages, APIs, links and slot content disappear; features requiring it go off too; data stays. Turning off a login feature can leave pages open.
- **Remove:** `npm run remove -- <f>` (never delete by hand). Refused while others require it. It lists what is left to edit and the SQL to drop data. Back up data worth keeping first.
- **Upgrade beside the working version** (small fixes: just edit it):
  1. `npm run replace -- tasks tasks_v2` (a disabled copy).
  2. Change the copy, keeping file names and the `__init__.py` exports. It uses the old folder's models: make only
     additive changes there, or give the copy its own with `--models`.
  3. `npm run switch -- tasks tasks_v2`, then migrate and build. Reverse the names to go back.
  4. Once proven, `npm run remove -- tasks` (its models, migrations and what they import are kept).
