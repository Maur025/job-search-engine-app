# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Proyecto

Buscador de ofertas de empleo, en fase inicial: ambas apps siguen casi como la plantilla. Licencia prevista: MIT, copyright `maur025`.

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
uv run fastapi dev             # servidor con recarga, :8000 (docs en /docs)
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

pytest y Vitest están configurados, pero aún no hay pruebas (`uv run pytest` y `pnpm test` terminan con error).

El orden de imports lo aplican Ruff y Prettier. CI: un workflow por app en `.github/workflows/`, sin pruebas.

## Arquitectura

- `app-server/`: FastAPI. La app vive en `src/app_server/main.py`; `fastapi dev` la encuentra por `[tool.fastapi] entrypoint` en `pyproject.toml`. Rutas bajo `/api`.
- `app-client/`: React Router 8 en modo framework con **SSR activo** (`react-router.config.ts`), Vite y Tailwind CSS 4 (tema en `app/app.css`, sin `tailwind.config`). Las rutas se declaran en `app/routes.ts`; los tipos `./+types/*` se generan con `typecheck`/`dev`. Alias `~/*` → `app/*` (repetido en `vitest.config.ts`). Interfaz en español.
- Cliente y servidor todavía no están conectados (sin proxy, CORS ni llamadas a la API).
