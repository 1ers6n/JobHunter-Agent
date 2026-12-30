# JobHunter Agent

JobHunter Agent es un proyecto local-first y monousuario para ayudar a perfiles junior de desarrollo de software a capturar, organizar y evaluar ofertas de empleo remoto.

El proyecto implementa hasta la Spec 004 un núcleo modular con persistencia SQLite, API local FastAPI, CLI mínima y dashboard web local vanilla (HTML/CSS/JS sin frameworks ni CDN). Las reglas de evaluación provienen de la Spec 001 y no cambian.

## Estado del proyecto

### Spec 001 — Evaluación determinista

Implementada y validada:

- Perfil profesional editable y eliminable.
- Captura manual de ofertas mediante CLI.
- Evaluación determinista con incompatibilidades excluyentes.
- Puntuación 40/20/20/10/10 con motivos y carencias.
- Tratamiento de datos `unknown` o ausentes.
- Prioridad de revisión para ofertas remotas sin país.
- Re-evaluación al modificar el perfil.

### Spec 002 — Persistencia y API

Implementada y validada mediante las tareas T1–T15:

- Dominio Python puro separado de FastAPI y SQLAlchemy.
- Servicios y puertos/repositorios sustituibles.
- Persistencia con SQLAlchemy 2 y SQLite.
- Migración automática e idempotente de datos JSON de Spec 001.
- API local FastAPI con perfil y CRUD de ofertas.
- Endpoint de evaluación recalculado con perfil y oferta vigentes.
- CLI mínima que reutiliza los mismos servicios y repositorios que la API.
- Datos fuera del repositorio por defecto.
- API configurada para escuchar únicamente en `127.0.0.1`.

### Spec 003 — Ingesta de ofertas

Implementada y validada mediante las tareas T1–T14:

- Vista previa determinista de texto plano (`POST /offers/preview`) sin persistencia.
- Extracción de campos, `unknown`, advertencias y suficiencia para evaluar.
- Importación confirmada (`POST /offers/import`) con detección de duplicados por URL.
- Comandos CLI `offer ingest-preview` y `offer ingest-save`.
- Sin automatización de LinkedIn ni captura desde URL/scraping.

### Spec 004 — Dashboard web local

Implementada y validada mediante las tareas T1–T12:

- Dashboard servido por FastAPI en `GET /`, con `/docs`, `/redoc` y `/openapi.json` operativos.
- HTML, CSS y JavaScript vanilla locales en `/static/`; sin CDN, fuentes remotas, `localStorage` ni JavaScript remoto.
- Formulario de perfil (`GET`/`PUT /profile`) que conserva lo introducido ante errores.
- Ingesta con vista previa, campos `unknown`, advertencias y confirmación explícita de importación.
- Listado, detalle separado en texto original/campos inferidos y borrado con confirmación visible.
- Evaluación en tiempo real con recomendación, incompatibilidad, `score`, desglose 40/20/20/10/10, carencias, advertencias y prioridad de revisión manual, sin historial.
- Errores HTTP 4xx/5xx visibles con código y detalle, sin perder datos introducidos.
- Diseño responsive verificado a 375 px y verificación manual documentada en `specs/004-local-dashboard/verification.md`.

## Arquitectura

```text
src/job_hunter/
├── domain/            # Modelos y evaluación determinista puros
├── ports/             # Contratos de repositorio
├── services/          # Casos de uso de perfil, ofertas y evaluación
├── infrastructure/    # SQLite, SQLAlchemy, JSON legado y configuración local
├── api/               # FastAPI, esquemas Pydantic y dashboard estático (static/)
└── cli/               # CLI mínima basada en argparse

tests/                 # Pruebas unitarias, infraestructura, API y CLI
specs/                 # Constitución, specs, planes y tareas SDD
```

Regla principal de dependencias:

```text
API / CLI → services → domain
infrastructure → ports + domain
```

El dominio no importa FastAPI, SQLAlchemy, Pydantic, HTTP, variables de entorno ni rutas de disco.

## Requisitos

- Python 3.13.
- Dependencias principales:
  - FastAPI
  - Pydantic
  - SQLAlchemy 2
  - HTTPX para pruebas
  - pytest y pytest-asyncio

El proyecto utiliza `pyproject.toml` para declarar el paquete y las dependencias.

## Instalación

Desde la raíz del repositorio:

```powershell
python -m pip install -e ".[test]"
```

Para incluir herramientas de desarrollo:

```powershell
python -m pip install -e ".[test,dev]"
```

## Pruebas

Ejecutar toda la suite:

```powershell
python -m pytest -q
```

Resultado de validación actual:

```text
139 passed, 1 warning
```

Las pruebas no necesitan credenciales ni red. Los repositorios SQLite se prueban con archivos temporales o motores en memoria. El dashboard incluye tests de HTML/CSS/JS servido, contratos API, integración y verificación manual en navegador local documentada en `specs/004-local-dashboard/verification.md`.

## Persistencia local

Por defecto, los datos deben ubicarse fuera del repositorio:

```text
%LOCALAPPDATA%\JobHunterAgent
```

Si `LOCALAPPDATA` no está disponible, se usa una ruta local equivalente bajo el directorio personal del usuario.

Las rutas dentro del repositorio se rechazan por configuración local.

## API local

La aplicación FastAPI se crea con:

```python
from job_hunter.api.app import create_app

app = create_app(database="ruta/fuera-del-repo/job-hunter.sqlite3")
```

El bind declarado es:

```text
127.0.0.1
```

No se debe desplegar públicamente sin autenticación y HTTPS.

### Endpoints disponibles

Dashboard y documentación:

- `GET /` — dashboard web local.
- `GET /static/styles.css` y `GET /static/app.js` — activos locales.
- `GET /docs`, `GET /redoc` y `GET /openapi.json`.

Perfil:

- `PUT /profile`
- `GET /profile`
- `DELETE /profile`

Ofertas:

- `POST /offers`
- `GET /offers`
- `GET /offers/{offer_id}`
- `PUT /offers/{offer_id}`
- `DELETE /offers/{offer_id}`
- `POST /offers/{offer_id}/evaluate`

Ingesta:

- `POST /offers/preview` — vista previa sin persistencia.
- `POST /offers/import` — importación confirmada con detección de duplicados.

La evaluación recalcula el resultado con el perfil y la oferta vigentes. No crea historial de evaluaciones.

El dashboard se sirve desde la misma aplicación FastAPI creada con `create_app`; no necesita un servidor frontend adicional. El bind declarado permanece en `127.0.0.1`.

## CLI

La CLI se invoca mediante `main()` durante las pruebas o puede integrarse en un punto de entrada del paquete.

Comandos disponibles:

```text
profile set <archivo-json>
profile show

offer add --id <id> --url <url> --text <texto>
offer list
offer get <id>
offer update <id> --text <texto>
offer delete <id>
offer evaluate <id>
offer ingest-preview --text <texto> [--url <url>]
offer ingest-save --text <texto> [--url <url>]
```

Ejemplo:

```powershell
python -c "from job_hunter.cli.app import main; raise SystemExit(main(['--database', 'C:/ruta/fuera/jobhunter.sqlite3', 'offer', 'list']))"
```

## Migración desde JSON

La primera ejecución puede incorporar automáticamente:

- `profile.json`
- `offers.json`

La migración:

- Conserva intactos los archivos de origen.
- Usa una transacción SQLite.
- Marca la migración como completada.
- Es idempotente al reiniciar.
- No reemplaza ni duplica una oferta existente con la misma URL.
- Evita estado parcial ante JSON inválido o errores de importación.

## Seguridad y privacidad

- No se incluyen credenciales, tokens ni secretos en el repositorio.
- No se almacenan contraseñas de portales de empleo.
- Los datos personales permanecen fuera del repositorio por defecto.
- La API escucha únicamente en loopback.
- El dashboard no usa CDN, activos remotos, `localStorage` ni `innerHTML` con datos de API.
- Las descripciones externas se consideran datos no confiables.
- No se implementa envío automático de candidaturas.

## Flujo de desarrollo SDD

Las decisiones y requisitos viven en:

- `docs/constitution.md`
- `specs/001-perfil-evaluacion-manual/`
- `specs/002-persistence-api/`
- `specs/003-offer-ingestion/`
- `specs/004-local-dashboard/`

La implementación sigue tareas pequeñas con pruebas primero. El estado de cada tarea está registrado en `tasks.md`.

## Limitaciones actuales

- No existen conectores externos de empleo ni scheduling.
- No hay frontend React; el dashboard es HTML/CSS/JS vanilla local.
- No hay historial persistido de evaluaciones.
- No hay publicación pública ni autenticación remota.
- El dashboard no automatiza LinkedIn, no captura desde URL ni envía candidaturas.
- La suite puede mostrar una advertencia de deprecación de `TestClient` procedente de FastAPI/Starlette y HTTPX.

## Repositorio

https://github.com/1ers6n/JobHunter-Agent
