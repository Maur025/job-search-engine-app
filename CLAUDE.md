# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Proyecto

Buscador de ofertas de empleo, en fase inicial: el servidor ya tiene base de datos; el cliente sigue casi como la plantilla. Licencia prevista: MIT, copyright `maur025`.

`references/job-search-engine-app-reference.md` es **solo una referencia de planificación**: sirve de guía, no se sigue rigurosamente. Specs e implementación se agregan progresivamente, planificando los detalles con el usuario antes de construir. No implementar algo solo porque aparezca ahí.

## Convenciones de código

Aplican a `app-client/` y `app-server/`.

- Nombres claros y declarativos para variables y funciones, que expliquen su propósito. Evitar nombres abreviados o de una letra como `t()` o `s = a + b`.
- Código y comentarios solo en inglés. El contenido (textos visibles, documentación) puede estar en español u otro idioma.
- Sin God classes ni archivos inmensos: dividir por responsabilidad.
- Reutilizar el código existente antes de crear código nuevo.

## Comandos

Cada app es independiente; no hay workspace ni comandos en la raíz.

Backend (`app-server/`, Python 3.14, `uv`):

```bash
uv sync                        # instalar dependencias
uv run alembic upgrade head    # crear o actualizar la base de datos
uv run fastapi dev             # servidor con recarga, :8000 (docs en /docs)
uv run pytest                  # pruebas
uv run alembic check           # modelos sin migración
uv run alembic revision --autogenerate -m "..."  # nueva migración
uv run ruff check              # lint (--fix para corregir)
uv run ruff format             # formatear (--check para solo verificar)
uv add <paquete>               # agregar dependencia (--dev para desarrollo)
```

Frontend (`app-client/`, `pnpm`):

```bash
pnpm install
pnpm dev            # :5173
pnpm build
pnpm start          # sirve el build SSR, :3000
pnpm typecheck      # genera tipos de rutas y ejecuta tsc
pnpm lint           # Oxlint; las advertencias también fallan (lint:fix corrige)
pnpm format         # Prettier (format:check para solo verificar)
```

Vitest está configurado, pero el cliente aún no tiene pruebas (`pnpm test` termina con error).

El orden de imports lo aplican Ruff y Prettier. CI: un workflow por app en `.github/workflows/`; el del servidor ejecuta migraciones, `alembic check` y pruebas, el del cliente no tiene pruebas.

## Versionado del esquema

- Todo cambio de esquema pasa por una migración; nunca editar la base a mano.
- Una migración ya integrada en `develop` no se edita; se corrige con otra nueva.
- Una sola revisión final (`head`).
- Revisar toda migración autogenerada antes de confirmarla e implementar `downgrade`. `alembic check` no detecta cambios en los `CHECK`.
- Antes de migrar una base con datos propios, copiar su archivo.

## Arquitectura

- `app-server/`: FastAPI. La app vive en `src/app_server/main.py`; `fastapi dev` la encuentra por `[tool.fastapi] entrypoint` en `pyproject.toml`. Rutas bajo `/api`.
- Base de datos: SQLite con SQLAlchemy 2 síncrono. Motor y base en `database/`, un archivo por modelo en `jobs/models/`, guardado en `jobs/storage.py`. `DATABASE_URL` (variable de entorno o `app-server/.env`). La app no arranca si el esquema no está al día.
- `app-client/`: React Router 8 en modo framework con **SSR activo** (`react-router.config.ts`), Vite y Tailwind CSS 4 (tema en `app/app.css`, sin `tailwind.config`). Las rutas se declaran en `app/routes.ts`; los tipos `./+types/*` se generan con `typecheck`/`dev`. Alias `~/*` → `app/*` (repetido en `vitest.config.ts`). Interfaz en español.
- Cliente y servidor todavía no están conectados (sin proxy, CORS ni llamadas a la API).
