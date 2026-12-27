# Job Search Engine: specs y fases

> Fecha: 2026-12-27 · Autor: maur025 · Licencia: MIT · Nombre provisional

## Alcance de la demo

La demo está lista cuando alguien clona el repositorio, ejecuta un comando y puede buscar, filtrar, evaluar y abrir ofertas sin configurar claves. Todo el procesamiento es determinista y los datos quedan en su equipo.

| Tema    | En la demo                                                                              | Después                                                                 |
| ------- | --------------------------------------------------------------------------------------- | ----------------------------------------------------------------------- |
| Fuentes | Get on Board y un conjunto de ofertas ficticias                                         | Jobicy, Jooble, ReliefWeb, alertas de portales bolivianos               |
| Ofertas | Cualquier área y modalidad; las ficticias cubren empleos presenciales y no tecnológicos | Cobertura real de empleo general en Bolivia                             |
| Resumen | Ficha con campos extraídos por reglas                                                   | Texto redactado con IA, opcional                                        |
| Riesgo  | Seis reglas con motivos visibles y marca manual                                         | Comparación salarial, dominios y apoyo de IA                            |
| Filtros | Texto, lugar, modalidad, área, salario, fuente, fecha, estado y riesgo                  | Búsquedas guardadas, palabras excluidas, experiencia, contrato e idioma |
| Uso     | Un usuario, en local, con Docker                                                        | Avisos y actualización programada                                       |

**Stack**

- Backend: Python, FastAPI, SQLAlchemy, Alembic y SQLite.
- Interfaz: React, React Router, Vite y Tailwind CSS.

## Definición de terminado

Una spec está terminada cuando se cumplen sus criterios propios y estos cinco:

1. Sus pruebas pasan sin acceder a internet.
2. El linter y la comprobación de tipos no reportan errores.
3. No hay claves, base de datos ni ofertas reales en el repositorio.
4. Un dato ausente se guarda y se muestra como «no especificado», nunca se inventa.
5. El README refleja cualquier comando o variable nueva.

Lo que no esté en una spec pasa a una fase posterior; no se agrega a mitad del trabajo.

## Specs de la demo

La demo se divide en ocho entregables. Cada casilla es un criterio que se puede comprobar.

### S1. Base del proyecto

Entrega el repositorio con backend, interfaz, licencia MIT y herramientas de calidad.

- [ ] `GET /api/health` responde 200
- [ ] `LICENSE` (MIT, copyright de `maur025`), `.env.example` y `.gitignore` están en el primer commit
- [ ] Un comando ejecuta todas las pruebas y otro el linter
- [ ] Las pruebas corren en cada push

### S2. Datos y migraciones

Entrega los modelos `sources`, `jobs`, `job_signals` y `user_jobs`. El estado y las notas del usuario viven separados de la oferta.

- [ ] Al arrancar sin base de datos, Alembic crea el esquema completo
- [ ] Al arrancar con una existente, conserva estados y notas
- [ ] `(source_id, external_id)` es único
- [ ] Volver a guardar una oferta actualiza sus datos y `last_seen_at`, sin duplicarla

### S3. Recolección segura

Entrega la interfaz `JobSource` y dos adaptadores: Get on Board y ofertas ficticias.

Get on Board ofrece [búsqueda pública por texto y país](https://apis.io/apis/get-on-board/get-on-board-search-api/). Sus [condiciones de uso](https://www.getonbrd.com/help/how-can-i-use-get-on-board-public-api-to-show-jobs-on-my-site) piden atribución, enlace al original, refresco cada 24 horas y retirar las ofertas que dejan de estar publicadas.

- [ ] Cada fuente tiene timeout, máximo de páginas y pausa entre peticiones
- [ ] Ante un `429` respeta `Retry-After` y se detiene tras tres fallos
- [ ] Una actualización manual antes de una hora se rechaza con un mensaje claro
- [ ] Si una fuente falla, las demás continúan y el error queda visible
- [ ] Las ofertas de Get on Board sin confirmar en 24 horas salen de la lista activa
- [ ] Hay al menos 30 ofertas ficticias, identificadas como tales, de áreas y modalidades variadas

### S4. Ficha rápida

Entrega puesto, empresa, lugar, modalidad, salario con moneda y periodo, requisitos, idioma y fecha límite. Primero usa los campos de la fuente; las reglas de texto solo completan los que faltan.

- [ ] La misma oferta produce siempre la misma ficha
- [ ] Cada campo indica si vino de la fuente o de una regla
- [ ] Funciona con textos en español e inglés
- [ ] En 30 ofertas revisadas a mano, al menos el 90 % de los campos extraídos es correcto

### S5. Nivel de riesgo

Entrega un puntaje que suma las señales detectadas. Muestra riesgo, no afirma que una oferta sea falsa.

| Señal                                                       | Puntos |
| ----------------------------------------------------------- | -----: |
| Pide un pago por postular, capacitarse o recibir materiales |     60 |
| Pide datos bancarios o contraseñas                          |     60 |
| Usa un enlace acortado                                      |     20 |
| Promete ingresos garantizados                               |     20 |
| No identifica a la empresa                                  |      5 |
| Solo ofrece WhatsApp o un correo gratuito como contacto     |      5 |

| Puntaje  | Nivel                  |
| -------- | ---------------------- |
| 0        | Sin señales detectadas |
| 1 a 19   | Bajo                   |
| 20 a 59  | Medio                  |
| 60 o más | Alto                   |

Los pesos son un punto de partida y se ajustan con ofertas revisadas.

- [ ] Cada señal muestra su motivo y el fragmento que la activó
- [ ] «Nunca pedimos pagos» no activa la señal de pago
- [ ] Cada regla tiene casos positivos y negativos en ambos idiomas
- [ ] La marca manual «confiable» o «sospechosa» prevalece y sobrevive a las actualizaciones
- [ ] Cambiar las reglas permite recalcular sin volver a descargar
- [ ] Ningún texto de la app llama «segura» a una oferta

### S6. API y filtros

Entrega listado, detalle, cambio de estado y notas, marca manual, fuentes y actualización. Los filtros consultan SQLite; solo la actualización llama a las fuentes.

- [ ] Los nueve filtros de la demo se pueden combinar
- [ ] Al filtrar por salario se puede incluir o excluir «no especificado»
- [ ] Las listas están paginadas y tienen un orden estable
- [ ] Una prueba confirma que filtrar no genera peticiones externas
- [ ] Los parámetros inválidos devuelven un error comprensible

### S7. Interfaz

Entrega lista con filtros, detalle con ficha y riesgo, y pantalla de fuentes.

- [ ] Los filtros quedan en la URL y se conservan al recargar
- [ ] «Ver publicación original» aparece en la lista y en el detalle
- [ ] Cada oferta muestra su fuente y cuándo se vio por última vez
- [ ] Se puede cambiar el estado: nueva, interesa, postulada o descartada
- [ ] El HTML externo se sanea y solo se aceptan enlaces `http` y `https`
- [ ] Hay estados de carga, vacío y error, y se puede usar en un celular

### S8. Empaquetado y documentación

Entrega una imagen Docker que sirve la API y la interfaz en un solo puerto, con SQLite en un volumen.

- [ ] `docker compose up` funciona desde un clon limpio y sin claves
- [ ] El puerto se publica solo en `127.0.0.1`
- [ ] Recrear el contenedor conserva los datos
- [ ] El README incluye instalación, capturas, arquitectura, fuentes y límites del detector
- [ ] El README aclara que MIT cubre el código, no las ofertas

## Orden de trabajo

Las ofertas ficticias van primero para que el resto avance sin depender de una API externa.

1. S1 y S2: proyecto que arranca y guarda datos.
2. S3 con ofertas ficticias y una versión mínima de S6 y S7: listar y abrir una oferta de principio a fin.
3. S3 con Get on Board.
4. S4 y S5: ficha y riesgo.
5. S6 y S7 completas: filtros, estados y detalle.
6. S8 y prueba desde un clon limpio.

La demo se cierra cuando se usa durante una semana para buscar trabajo y se corrigen los fallos que impidan usarla. Las ideas nuevas de esa semana pasan a la fase 1.

## Fases posteriores

La demo cumple el papel de MVP. Cada fase empieza cuando se cumple la condición de cierre de la anterior.

| Fase                        | Resultado                                                                                       | Se cierra cuando                                                |
| --------------------------- | ----------------------------------------------------------------------------------------------- | --------------------------------------------------------------- |
| 1. Bolivia y empleo general | Ingreso manual, alertas por correo y una API general si cubre Bolivia                           | Llegan ofertas bolivianas reales de al menos dos fuentes        |
| 2. Búsqueda diaria          | Búsquedas guardadas, más filtros, deduplicación entre fuentes, avisos y nuevas reglas de riesgo | Las novedades se revisan sin abrir cada portal                  |
| 3. IA opcional              | Resumen redactado y apoyo a la clasificación con Ollama o una clave propia                      | Mejora los resultados de las reglas en ofertas revisadas a mano |

### Cómo se integra la IA

La IA complementa los datos deterministas y nunca los reemplaza.

- Recibe la ficha, las señales y los fragmentos originales que las respaldan. Así puede detectar un error de extracción en lugar de repetirlo.
- Su resultado se guarda aparte, con el modelo y la fecha, y se muestra como generado.
- Puede sugerir un cambio de riesgo, pero no baja el nivel calculado por las reglas.
- Está desactivada por defecto; la app funciona completa sin ella.
- Antes de enviar ofertas a un proveedor externo se revisan las condiciones de cada fuente. Get on Board prohíbe usar sus datos para entrenar modelos.

## Decisiones tomadas

- Nombre provisional: **Job Search Engine**.
- Licencia MIT con copyright de `maur025`.

## Preguntas abiertas

Se resuelven antes de la fase 1 y no bloquean la demo.

- [ ] ¿Jooble cubre Bolivia y qué cuota da su clave gratuita?
- [ ] ¿Qué portales bolivianos envían alertas por correo con el enlace a cada oferta?
