# Job Search Engine

A job offer search engine. The name is provisional.

## Status

Early stage. The server has a SQLite database with versioned migrations and exposes only a health check; the client shows a landing page. They are not connected to each other, and there is no job search yet.

## Stack

- **Server:** Python, FastAPI, SQLite, SQLAlchemy, Alembic, uv, Ruff, pytest.
- **Client:** React, React Router (SSR), Vite, Tailwind CSS, TypeScript, pnpm, Oxlint, Prettier, Vitest.

## Structure

```
.
├── app-client/          # Web client
├── app-server/          # API
├── references/          # Planning notes (not a commitment)
├── specs/               # Specifications, one per feature
└── .github/workflows/   # CI, one workflow per app
```

Each app is independent: there is no workspace and there are no commands at the root.

## Requirements

- [uv](https://docs.astral.sh/uv/), which installs Python 3.14 if needed
- Node.js 22.22+, 24 or 26+
- [pnpm](https://pnpm.io/) 12

## Getting started

Server, at `http://localhost:8000` (API docs at `/docs`):

```bash
cd app-server
uv sync
uv run alembic upgrade head   # create or update the database
uv run fastapi dev
```

The server does not start until the database is up to date. Configuration and migrations are described in [the server README](app-server/README.md).

Client, at `http://localhost:5173`:

```bash
cd app-client
pnpm install
pnpm dev
```

## Quality checks

| Check            | Server (`app-server/`)         | Client (`app-client/`) |
| ---------------- | ------------------------------ | ---------------------- |
| Lint             | `uv run ruff check`            | `pnpm lint`            |
| Fix lint issues  | `uv run ruff check --fix`      | `pnpm lint:fix`        |
| Format           | `uv run ruff format`           | `pnpm format`          |
| Check formatting | `uv run ruff format --check`   | `pnpm format:check`    |
| Type check       | Not set up                     | `pnpm typecheck`       |
| Tests            | `uv run pytest`                | `pnpm test`            |

Vitest is configured, but the client has no tests yet, so `pnpm test` exits with an error.

## CI

GitHub Actions runs one workflow per app on every push that changes that app or its workflow file. Both workflows check lint and formatting. The server one also applies the migrations, checks that they match the models and runs the tests; the client one also type checks and builds, without tests.

## License

[MIT](LICENSE) © maur025
