# Job Search Engine: server

FastAPI application. The code lives in `src/app_server/`.

## Setup

```bash
uv sync
```

## Development

```bash
uv run fastapi dev
```

The server runs at `http://localhost:8000`, with interactive docs at `/docs`.

## Endpoints

| Method | Path          | Response             |
| ------ | ------------- | -------------------- |
| `GET`  | `/api/health` | `{"status": "ok"}`   |

## Quality checks

```bash
uv run ruff check            # lint, including import order
uv run ruff check --fix      # fix lint issues
uv run ruff format           # format
uv run ruff format --check   # check formatting
```

## Tests

pytest is configured to look in `tests/`, but there are no tests yet, so `uv run pytest` exits with an error.
