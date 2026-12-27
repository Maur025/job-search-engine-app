# SPEC 01 — Base del proyecto

> **Status:** Implementado
> **Depends on:** —
> **Date:** 2026-12-27
> **Objective:** Dejar el repositorio limpio, documentado y con lint, formato y CI en ambas apps, listo para construir funcionalidades.

## Scope

**In:**

- `README.md` general en inglés, `LICENSE` MIT (copyright `maur025`) y `.gitignore` en la raíz.
- Backend dentro del paquete `src/app_server/`, con `GET /api/health` como único endpoint propio.
- Ruff para lint y formato en Python, con orden de imports activo.
- Oxlint para lint y Prettier para formato en el cliente, con orden de imports activo.
- pytest y Vitest instalados y configurados, sin pruebas escritas ni ejecutadas.
- Dos workflows de GitHub Actions aislados, uno por app.
- Limpieza de la plantilla en ambas apps y eliminación de los archivos Docker del cliente.
- README de cada app y `CLAUDE.md` actualizados.

**Out of scope (for future specs):**

- Escribir pruebas y ejecutarlas en CI.
- Comandos unificados en la raíz.
- Hooks de pre-commit.
- Verificación de tipos en Python.
- Conexión entre cliente y API (proxy, CORS, llamadas).
- Docker y `docker compose`.
- Base de datos, migraciones y `.env.example` (todavía no hay variables).

## Data model

Esta spec no introduce estructuras persistentes. El único contrato nuevo es la respuesta de `GET /api/health`, con código 200:

```json
{ "status": "ok" }
```

## Implementation plan

1. **Archivos raíz.** Crear `LICENSE` (MIT, 2026, `maur025`) y `.gitignore` con archivos de sistema, editores, `.env` y logs. Los `.gitignore` de cada app se conservan.
2. **Mover el backend.**
   - Crear `app-server/src/app_server/main.py` con `app` y `GET /api/health`.
   - Borrar `app-server/main.py`, incluidos `/` y `/items/{item_id}`.
   - Vaciar `src/app_server/__init__.py` y quitar `[project.scripts]` de `pyproject.toml`.
   - Agregar `entrypoint = "app_server.main:app"` en `[tool.fastapi]`.
   - Prueba manual: `uv run fastapi dev` y abrir `/api/health`.
3. **Ruff.** Agregarlo al grupo `dev` con `uv add --dev ruff`. Configurar en `pyproject.toml` las reglas `E`, `F`, `I`, `UP` y `B`; `I` ordena los imports. Aplicar lint y formato.
4. **pytest.** Agregarlo al grupo `dev` y configurar `testpaths = ["tests"]`. No crear pruebas.
5. **Limpiar el cliente.**
   - Borrar `app/welcome/` completo, `Dockerfile` y `.dockerignore`.
   - Dejar en `app/routes/home.tsx` una portada mínima en español con el nombre «Job Search Engine» y una descripción breve; actualizar también `meta`.
   - En `app/root.tsx`, usar `lang="es"` y traducir los textos de `ErrorBoundary`.
6. **Prettier.** Instalar `prettier` y `@ianvs/prettier-plugin-sort-imports`. Crear `.prettierrc.json` y `.prettierignore` (`build`, `.react-router`, `pnpm-lock.yaml`). Agregar los scripts `format` y `format:check`, y formatear.
7. **Oxlint.** Instalar `oxlint`, crear `.oxlintrc.json` con los plugins `react`, `typescript`, `import` y `jsx-a11y`. Agregar los scripts `lint` y `lint:fix`. `lint` falla también con advertencias.
8. **Vitest.** Instalar `vitest`. Crear `vitest.config.ts`, separado de `vite.config.ts`, con `globals: false`, entorno `node` y el alias `~/*`. Agregar el script `test` con `vitest run`. No crear pruebas.
9. **CI del servidor.** Crear `.github/workflows/server-ci.yml`: `uv sync --locked`, `uv run ruff check` y `uv run ruff format --check`.
10. **CI del cliente.** Fijar pnpm con `packageManager` en `package.json`. Crear `.github/workflows/client-ci.yml` con Node 24: `pnpm install --frozen-lockfile`, `lint`, `format:check`, `typecheck` y `build`.
11. **Documentación.**
    - `README.md` raíz en inglés: propósito, estado inicial, stack, estructura, requisitos, puesta en marcha de cada app, comandos de calidad, CI y licencia. No presenta como existentes las funciones planificadas.
    - README de cada app en inglés, con sus comandos vigentes y sin texto de plantilla.
    - `CLAUDE.md`: nuevos comandos y arquitectura; quitar el aviso del Dockerfile y la nota de que no hay linter.

Condiciones comunes de ambos workflows:

- Se activan en `push` a cualquier rama, filtrados por `paths`.
- Cada uno observa la carpeta de su app y su propio archivo de workflow.
- Tienen permisos `contents: read` y no ejecutan pruebas.

## Acceptance criteria

- [x] Existen `README.md` en inglés, `LICENSE` MIT con `maur025` y `.gitignore` en la raíz.
- [x] Desde `app-server/`, `uv run fastapi dev` levanta el servidor sin indicar un archivo.
- [x] `GET /api/health` responde 200 con `{"status": "ok"}`.
- [x] `GET /` y `GET /items/1` responden 404.
- [x] No existen `app-server/main.py` ni el script `app-server`.
- [x] `uv run ruff check` y `uv run ruff format --check` terminan con código 0.
- [x] `pnpm lint`, `pnpm format:check`, `pnpm typecheck` y `pnpm build` terminan con código 0.
- [x] Con imports desordenados, `ruff check` falla en el servidor y `format:check` falla en el cliente.
- [x] `uv run pytest --version` y `pnpm exec vitest --version` funcionan.
- [x] No hay archivos de prueba en el repositorio y ningún workflow ejecuta pruebas.
- [x] La portada muestra «Job Search Engine» y el HTML usa `lang="es"`.
- [x] No existen `app-client/app/welcome/`, `app-client/Dockerfile` ni `app-client/.dockerignore`.
- [x] Un push que solo cambia `app-client/` ejecuta únicamente el CI del cliente.
- [x] Un push que solo cambia `app-server/` ejecuta únicamente el CI del servidor.
- [x] Los comandos de los tres README y de `CLAUDE.md` existen y funcionan.

## Decisions

Confirmadas por el usuario:

- **Sí:** app en `src/app_server/`. Facilita los imports de futuros módulos y pruebas.
- **Sí:** Ruff en Python; Oxlint y Prettier en el cliente, todos con el orden de imports a cargo del formateador o linter.
- **Sí:** pytest y Vitest solo configurados. Hoy no hay lógica que justifique pruebas.
- **Sí:** Vitest sin globals. Cada archivo importa explícitamente lo que usa.
- **Sí:** dos workflows separados por carpeta. Mantiene aisladas las apps.
- **Sí:** README en inglés e interfaz en español.
- **No:** hooks de pre-commit. El control queda en CI.
- **No:** comandos en la raíz. Se evaluarán en otra spec.
- **No:** corregir el Dockerfile. El empaquetado tendrá su propia spec.
- **No:** verificador de tipos en Python por ahora. Casi no hay código que tipar.

Propuestas al redactar, por revisar antes de aprobar:

- **Sí:** `@ianvs/prettier-plugin-sort-imports`. Prettier no ordena imports por sí solo.
- **Sí:** configuración de Vitest separada. Evita cargar el plugin de React Router en las pruebas.
- **Sí:** Node 24 en CI. Es la versión que usaba el Dockerfile y cumple el mínimo de React Router (22.22).
- **Sí:** CI solo en `push`. Agregar `pull_request` duplicaría ejecuciones en ramas propias.
- **No:** Testing Library ni DOM simulado. Se agregan con la primera prueba de componentes.

## Risks

| Riesgo                                                                              | Mitigación                                                 |
| ----------------------------------------------------------------------------------- | ---------------------------------------------------------- |
| Sin pruebas, `pytest` y `vitest run` terminan con error.                            | El CI no los ejecuta y los README lo aclaran.              |
| Un workflow omitido por `paths` queda pendiente si se marca como check obligatorio. | No marcarlos como obligatorios mientras usen este filtro.  |
| Los PR desde forks no activan el CI.                                                | Agregar `pull_request` cuando haya colaboradores externos. |

## What is **not** in this spec

- Pruebas escritas o ejecutadas en CI.
- Comandos raíz ni hooks de pre-commit.
- Conexión entre cliente y API.
- Docker, base de datos y migraciones.
- Tipos en Python.

Cada uno, si llega, va en su propia spec.
