# SPEC 02 — Base de datos y migraciones

> **Status:** Implementado
> **Depends on:** SPEC 01
> **Date:** 2026-12-31
> **Objective:** Dar al servidor una base SQLite con esquema versionado por migraciones, donde guardar ofertas sin duplicarlas ni perder los datos del usuario.

## Scope

**In:**

- SQLite con SQLAlchemy 2 síncrono y modelos tipados.
- Tablas `sources`, `jobs`, `job_signals` y `user_jobs`.
- Alembic, con una migración inicial y `downgrade` obligatorio.
- Verificación al arrancar: la app no inicia si el esquema no está al día.
- Función que inserta o actualiza una oferta sin duplicarla.
- Configuración con `DATABASE_URL`, `.env` y `.env.example`.
- Primeras pruebas del servidor, ejecutadas en CI.
- README y `CLAUDE.md` actualizados.

**Out of scope (for future specs):**

- Endpoints que lean o escriban la base, y la sesión como dependencia de FastAPI.
- Recolección de ofertas, ofertas ficticias y datos iniciales de `sources`.
- Reglas de riesgo que llenen `job_signals`.
- Requisitos de la oferta y origen de cada campo (fuente o regla).
- Regla exacta que define una oferta «activa».
- Historial de cambios por fila.
- Docker y copias de seguridad automáticas.

## Data model

### Columnas comunes

Todas las tablas de dominio llevan:

| Columna      | Tipo         | Regla                                            |
| ------------ | ------------ | ------------------------------------------------ |
| `id`         | UUID         | Clave primaria, UUIDv7 generado con `uuid.uuid7` |
| `created_at` | Fecha y hora | Se asigna al insertar y no cambia                |
| `updated_at` | Fecha y hora | Se asigna al insertar y al modificar los datos   |

### `sources`

| Columna       | Tipo  | Nulo | Regla                          |
| ------------- | ----- | ---- | ------------------------------ |
| `slug`        | Texto | No   | Único, p. ej. `get-on-board`   |
| `name`        | Texto | No   | Nombre visible                 |
| `website_url` | Texto | Sí   | Enlace para atribuir la fuente |

### `jobs`

| Columna                    | Tipo         | Nulo | Regla                                    |
| -------------------------- | ------------ | ---- | ---------------------------------------- |
| `source_id`                | UUID         | No   | FK a `sources`, `RESTRICT`               |
| `external_id`              | Texto        | No   | Único junto con `source_id`              |
| `title`                    | Texto        | No   |                                          |
| `url`                      | Texto        | No   | Publicación original                     |
| `description`              | Texto        | Sí   |                                          |
| `company`                  | Texto        | Sí   |                                          |
| `location`                 | Texto        | Sí   | Texto original de la fuente              |
| `country`                  | Texto        | Sí   | ISO 3166-1 alfa-2, p. ej. `BO`           |
| `modality`                 | Texto        | Sí   | `onsite`, `hybrid`, `remote`             |
| `area`                     | Texto        | Sí   | Texto libre                              |
| `salary_min`, `salary_max` | Float        | Sí   | No negativos; `salary_min <= salary_max` |
| `salary_currency`          | Texto        | Sí   | ISO 4217, p. ej. `BOB`                   |
| `salary_period`            | Texto        | Sí   | `hour`, `day`, `week`, `month`, `year`   |
| `language`                 | Texto        | Sí   | ISO 639-1, p. ej. `es`                   |
| `deadline`                 | Fecha        | Sí   |                                          |
| `published_at`             | Fecha y hora | Sí   |                                          |
| `first_seen_at`            | Fecha y hora | No   | Primera vez vista en la fuente           |
| `last_seen_at`             | Fecha y hora | No   | Última vez vista en la fuente            |

Índices adicionales: `published_at` y `last_seen_at`.

### `job_signals`

| Columna   | Tipo   | Nulo | Regla                                    |
| --------- | ------ | ---- | ---------------------------------------- |
| `job_id`  | UUID   | No   | FK a `jobs`, `CASCADE`                   |
| `code`    | Texto  | No   | Único junto con `job_id`; sin CHECK      |
| `points`  | Entero | No   | No negativo                              |
| `reason`  | Texto  | No   | Motivo visible                           |
| `excerpt` | Texto  | Sí   | Fragmento que activó la señal, si existe |

### `user_jobs`

| Columna         | Tipo  | Nulo | Regla                                                          |
| --------------- | ----- | ---- | -------------------------------------------------------------- |
| `job_id`        | UUID  | No   | FK a `jobs`, `RESTRICT`; única                                 |
| `status`        | Texto | No   | `new`, `interested`, `applied`, `discarded`; por defecto `new` |
| `notes`         | Texto | Sí   |                                                                |
| `risk_override` | Texto | Sí   | `trusted`, `suspicious`                                        |

### Convenciones

- `NULL` significa «no especificado».
- Los valores cerrados se guardan como texto en inglés, con `CHECK` en la base y `StrEnum` en Python.
- Las fechas con hora se guardan en UTC. Un tipo propio rechaza las que no tienen zona y las devuelve con zona UTC.
- Los montos usan `Float`.
- Todas las restricciones e índices tienen nombre, mediante la `naming_convention` de `MetaData`.
- Una oferta sin fila en `user_jobs` equivale a `new`. La fila se crea con el primer cambio del usuario.
- Una oferta retirada por su fuente no se borra. Su vigencia se deduce de `last_seen_at`.

### Guardar una oferta

```python
def save_job(session: Session, job_data: JobData, seen_at: datetime) -> Job: ...
```

- `JobData` es una dataclass inmutable con las columnas de `jobs`, sin `id` ni las fechas de control (`created_at`, `updated_at`, `first_seen_at`, `last_seen_at`).
- Busca por `(source_id, external_id)`.
- Si no existe, inserta con `first_seen_at` y `last_seen_at` iguales a `seen_at`.
- Si existe, reemplaza todos los campos de la fuente, también con `NULL`, y actualiza `last_seen_at`.
- `updated_at` cambia solo si cambió algún campo de la fuente, no por refrescar `last_seen_at`.
- Nunca modifica `id`, `first_seen_at`, `created_at` ni `user_jobs`.
- No confirma la transacción; eso corresponde a quien la llama.

### Archivos

```
app-server/
├── .env.example
├── alembic.ini
├── data/                      # ignorada por git
├── src/app_server/
│   ├── main.py                # agrega lifespan con la verificación
│   ├── settings.py
│   ├── database/
│   │   ├── engine.py          # motor y ajustes de SQLite
│   │   ├── base.py            # Base, columnas comunes, nombres
│   │   ├── types.py           # fecha y hora UTC
│   │   ├── schema_check.py    # compara la base con la última revisión
│   │   └── migrations/        # env.py, script.py.mako, versions/
│   └── jobs/
│       ├── models/            # un archivo por modelo
│       │   ├── __init__.py    # reexporta los cuatro modelos
│       │   ├── source.py      # Source
│       │   ├── job.py         # Job
│       │   ├── job_signal.py  # JobSignal
│       │   └── user_job.py    # UserJob
│       ├── enums.py
│       └── storage.py         # JobData y save_job
└── tests/
```

## Implementation plan

1. **Configuración.**
   - Agregar `pydantic-settings` como dependencia directa.
   - Crear `settings.py` con `DATABASE_URL`. Carga siempre `app-server/.env`, sin depender del directorio actual.
   - Prioridad: variable de entorno, `.env`, valor por defecto `sqlite:///data/job_search.db`.
   - Las rutas SQLite relativas se resuelven desde `app-server/`. Una URL que no sea SQLite se rechaza con un mensaje claro.
   - Crear `.env.example` en inglés, con la variable explicada y solo valores de ejemplo.
   - Agregar `/data/` a `app-server/.gitignore`. `.env` ya está ignorado allí y en la raíz; comprobar que `.env.example` no lo esté.
2. **Motor.** Agregar `sqlalchemy`. Crear `database/engine.py`, que crea la carpeta del archivo, activa `foreign_keys` en cada conexión e inicia las transacciones con `BEGIN` explícito, para que un cambio de esquema fallido se revierta.
3. **Modelos.** Crear `base.py`, `types.py`, `jobs/enums.py` y la carpeta `jobs/models/`, con un archivo por modelo. Su `__init__.py` reexporta los cuatro, para que Alembic los registre con un solo import.
4. **Alembic.**
   - Agregar `alembic` y crear `alembic.ini` y `database/migrations/`.
   - `env.py` toma la URL de `settings.py`, usa los metadatos de los modelos y activa `render_as_batch`.
   - Durante la migración desactiva `foreign_keys` antes de abrir la transacción y ejecuta `PRAGMA foreign_key_check` antes de confirmar.
   - Los archivos se nombran con fecha, revisión y descripción. La plantilla cumple las reglas de Ruff.
5. **Migración inicial.** Generarla con `--autogenerate`, revisarla a mano e incluir `downgrade`. Prueba manual: `uv run alembic upgrade head` y `uv run alembic check`.
6. **Verificación de arranque.** Crear `schema_check.py` y llamarlo desde el `lifespan` de `main.py`. Si la revisión no coincide, el error muestra la actual, la esperada y el comando `uv run alembic upgrade head`. No modifica el esquema.
7. **Guardado.** Crear `jobs/storage.py` con `JobData` y `save_job`.
8. **Pruebas.** Escribirlas sobre un archivo SQLite temporal creado con las migraciones, nunca con `create_all`. Cubren configuración, migraciones, restricciones, arranque y `save_job`.
9. **CI.** Agregar a `server-ci.yml`: `uv run alembic upgrade head`, `uv run alembic check` y `uv run pytest`.
10. **Documentación.** Actualizar el README raíz, el del servidor y `CLAUDE.md`: configuración, comandos de migración, pruebas y CI. Incluir las reglas de versionado.

Reglas de versionado del esquema:

- Todo cambio de esquema pasa por una migración; nunca se edita la base a mano.
- Una migración ya integrada en `develop` no se edita. Se corrige con otra nueva.
- Hay una sola revisión final (`head`).
- Toda migración autogenerada se revisa antes de confirmarla e implementa `downgrade`.
- Antes de migrar una base con datos propios, se copia su archivo.

## Acceptance criteria

- [x] En un clon limpio, `uv run alembic upgrade head` crea `app-server/data/job_search.db` con las cuatro tablas.
- [x] El comando usa el mismo archivo si se ejecuta desde otro directorio con `uv run --project` y `alembic -c`.
- [x] `uv run alembic check` no detecta diferencias entre modelos y esquema.
- [x] `upgrade head`, `downgrade base` y `upgrade head` terminan sin errores en una base vacía.
- [x] Cambiar `DATABASE_URL` en `app-server/.env` cambia el archivo usado por la app y por Alembic.
- [x] Una variable de entorno `DATABASE_URL` prevalece sobre `.env`.
- [x] `git check-ignore` confirma que `.env` y `data/` están ignorados, y que `.env.example` no.
- [x] `.env.example` no contiene credenciales ni datos reales.
- [x] Con la base sin migrar, la app no arranca y el error incluye `uv run alembic upgrade head`.
- [x] Con la base migrada, `GET /api/health` responde 200 con `{"status": "ok"}`.
- [x] Cada modelo está en su propio archivo dentro de `jobs/models/` y no existe `jobs/models.py`.
- [x] Todas las claves primarias son UUIDv7, y todas las tablas de dominio tienen `created_at` y `updated_at`.
- [x] La base rechaza una pareja `(source_id, external_id)` repetida.
- [x] La base rechaza valores fuera de lista en `modality`, `salary_period`, `status` y `risk_override`.
- [x] La base rechaza una oferta con `source_id` inexistente.
- [x] La base rechaza borrar una oferta que tiene fila en `user_jobs`.
- [x] Guardar dos veces la misma oferta deja una sola fila, con los datos nuevos y `last_seen_at` actualizado.
- [x] Volver a guardar una oferta conserva `id`, `first_seen_at`, `created_at`, y el estado y las notas del usuario.
- [x] Un campo que la fuente deja vacío pasa a `NULL`.
- [x] Volver a guardar una oferta sin cambios no modifica `updated_at`.
- [x] `uv run pytest`, `uv run ruff check` y `uv run ruff format --check` terminan con código 0.
- [x] El CI del servidor ejecuta las migraciones, `alembic check` y las pruebas.
- [x] Los README y `CLAUDE.md` ya no dicen que el servidor carece de pruebas.

## Decisions

Confirmadas por el usuario:

- **Sí:** SQLite. Basta para un usuario en local y no exige un servicio.
- **No:** PostgreSQL. Obligaría a introducir Docker ahora.
- **Sí:** SQLAlchemy con Alembic. Separa los modelos de la base de los esquemas de la API.
- **No:** SQLModel ni SQL puro. Uno mezcla capas y el otro repite código.
- **Sí:** acceso síncrono. El asíncrono no aporta ventajas con SQLite local.
- **Sí:** las cuatro tablas de la referencia, aunque `job_signals` quede vacía hasta su spec.
- **Sí:** UUIDv7 en todas las tablas. Evita complicaciones futuras con los ids y mantiene el orden temporal.
- **Sí:** `created_at` y `updated_at` en todas las tablas, como control básico de cambios.
- **Sí:** migraciones manuales con verificación al arrancar. La app nunca altera el esquema por su cuenta.
- **Sí:** `downgrade` obligatorio y probado.
- **Sí:** `DATABASE_URL` configurable desde `.env`, con `.env.example` versionado.
- **Sí:** texto con `CHECK` para valores cerrados. **No:** tablas de catálogo, por los joins adicionales.
- **Sí:** deducir la vigencia de `last_seen_at`. **No:** borrar ofertas, porque se perderían estado y notas.
- **Sí:** una fila por señal. El puntaje se calcula sumando.
- **Sí:** crear `user_jobs` con el primer cambio del usuario.
- **Sí:** reemplazar por `NULL` lo que la fuente retira. Así no se muestran datos obsoletos.
- **Sí:** pruebas escritas y ejecutadas en CI desde esta spec.
- **Sí:** carpeta `models/` con un archivo por modelo. **No:** un único `models.py`, para mantenerlos separados.

Propuestas al redactar, por revisar antes de aprobar:

- **Sí:** `updated_at` ignora el refresco de `last_seen_at`. De otro modo, ambas columnas dirían lo mismo.
- **Sí:** `Float` para salarios. Se muestran y filtran, no se suman, y SQLite no tiene un decimal nativo.
- **Sí:** `area` como texto libre. Las categorías se definen cuando haya datos reales.
- **Sí:** `RESTRICT` en `user_jobs`. Protege las notas ante un borrado accidental.
- **Sí:** columnas de `sources` limitadas a `slug`, `name` y `website_url`. La recolección agregará las suyas.
- **Sí:** migraciones dentro del paquete. La verificación de arranque las encuentra sin depender del directorio actual.

## Risks

| Riesgo                                                                                                       | Mitigación                                                                                           |
| ------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------- |
| El modo batch recrea tablas; con `foreign_keys` activo, borrar la original elimina en cascada `job_signals`. | `env.py` desactiva `foreign_keys` al migrar y ejecuta `foreign_key_check` antes de confirmar.        |
| Alembic no detecta cambios en los `CHECK`, así que `alembic check` puede pasar con valores desactualizados.  | Las pruebas verifican los valores contra la base migrada y toda migración se revisa a mano.          |
| `downgrade` puede eliminar datos.                                                                            | El README pide copiar el archivo antes de migrar una base con datos propios.                         |
| La app deja de arrancar en un clon recién instalado hasta migrar.                                            | El error indica el comando y los README lo incluyen en la puesta en marcha.                          |
| Un paquete instalado fuera del repositorio no encontraría `app-server/.env` ni `data/`.                      | Hoy se usa instalación editable. La spec de Docker definirá `DATABASE_URL` como variable de entorno. |

## What is **not** in this spec

- Endpoints y sesión como dependencia de FastAPI.
- Recolección, ofertas ficticias y datos iniciales.
- Reglas de riesgo y extracción de la ficha.
- Historial de cambios por fila.
- Docker y copias de seguridad automáticas.

Cada uno, si llega, va en su propia spec.
