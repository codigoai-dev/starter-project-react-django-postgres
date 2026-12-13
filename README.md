# Free Django + React + PostgreSQL Starter Template

CodigoAi gives you and your coding agent a working foundation. Add the theme, sign-in and product features your app needs as you build. Starting with fewer assumptions leaves you free to choose your tools and can save agent credits on rework.

[Free Django + React + PostgreSQL starter template: details and setup](https://codigoai.dev/library/stacks/react-django-postgres).

Related: [React + FastAPI](https://github.com/codigoai-dev/starter-project-react-fastapi-postgres) · [React + Go + PostgreSQL](https://github.com/codigoai-dev/starter-project-react-go-postgres) · [Next.js + PostgreSQL](https://github.com/codigoai-dev/starter-project-nextjs-postgres) · [All starter templates](https://codigoai.dev/library/stacks).

**Stack:** React (TypeScript with Vite), Django (Python), PostgreSQL. Django models and migrations manage data.

Fixed public pages ship as HTML. Pages with data loaders serve metadata and load their content in the browser.

## Project structure

- `core/` owns the workflows the app needs to work and the utilities they share.
- `features/<name>/` holds optional modules. Core works with every feature turned off.
- `app/` connects the modules. Their manifests register pages, navigation and slots.

Follow [AGENTS.md](AGENTS.md) for module boundaries, project-specific security and how to verify changes.

## Run

Needs Python 3.12+, Node.js 24+, and PostgreSQL once you store data.

```bash
git clone https://github.com/codigoai-dev/starter-project-react-django-postgres.git
cd starter-project-react-django-postgres
npm install
npm run setup
npm run dev
```

Open http://localhost:3000 for a short manual page (`welcome.html`). Delete it when you build the home page. For production: `npm run build`, then `npm start`.

Set `SITE_URL` to the public origin when deploying behind an HTTPS proxy. Configure `ALLOWED_HOSTS` for any additional hosts you serve.

## Add a module

```bash
npm run new -- core products products   # a core page
npm run new -- pay_card --slot checkout.payment   # a feature that fills a slot
npm run new -- docs docs                # a feature with a public page
npm run remove -- docs                  # remove a feature cleanly
```

Disable a feature in its manifest with `"enabled": false`. Use `npm run replace` and `npm run switch` to prepare and activate a replacement.

## Database

```bash
cp .env.example .env                    # edit DATABASE_URL if yours differs
npm run new -- core --models            # models.py for a module
npm run manage -- makemigrations core   # after changing models
npm run migrate                         # creates the tables
```

No PostgreSQL yet? Install it from postgresql.org, or with Docker: `docker run -d -p 127.0.0.1:5432:5432 -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=app postgres`.

## Where things go

- Set the site name, description and indexing policy in `core/site.json`. Use server-side access controls for private pages.
- Set shared styles in `core/frontend/styles/theme.css` and edit the menu and footer in `core/frontend/shell/`.
- Fixed text or data: `content/` in the module. Tests: `*.test.ts` or `*_test.py` beside the code.

## License

MIT, see `LICENSE`. Made by Aileen Suarez. See more at [codigoai.dev](https://codigoai.dev).
