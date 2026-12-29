# Plan — Spec 002 Persistencia y gestión local de perfiles y ofertas

## Archivos previstos

- `pyproject.toml` — dependencias, scripts y configuración de pytest/ruff/mypy.
- `src/job_hunter/domain/` — entidades y lógica pura de perfil, oferta y evaluación.
- `src/job_hunter/services/` — casos de uso para perfil, ofertas, evaluación y migración.
- `src/job_hunter/ports/` — protocolos para repositorios y reloj.
- `src/job_hunter/infrastructure/sqlalchemy/` — modelos, sesión SQLAlchemy 2 y repositorios SQLite.
- `src/job_hunter/infrastructure/json/` — adaptador de lectura de `profile.json` y `offers.json`.
- `src/job_hunter/api/` — aplicación FastAPI y esquemas Pydantic de entrada/salida.
- `src/job_hunter/cli/` — comandos mínimos y equivalentes al CRUD/API.
- `tests/unit/` — dominio, servicios y migración con dobles en memoria.
- `tests/infrastructure/` — repositorios SQLAlchemy con SQLite temporal.
- `tests/api/` — pruebas HTTP locales sin escuchar en red.
- `tests/cli/` — pruebas de comandos y paridad con API.

## Límites de dependencia

- `domain` no importa FastAPI, SQLAlchemy, Pydantic, HTTP, variables de entorno ni rutas de disco.
- `services` solo depende de `domain` y protocolos definidos en `ports`.
- `infrastructure` implementa puertos y puede importar SQLAlchemy, SQLite y JSON.
- `api` y `cli` validan datos externos y delegan en `services`; no contienen reglas de negocio.
- El reloj se inyecta en servicios y migración como `Callable[[], datetime]`.
- Las rutas de datos se construyen fuera del dominio y se pasan como configuración.

## Responsabilidades principales

| Área | Responsabilidad | RF cubiertos |
|---|---|---|
| Dominio | Modelos puros, validación y evaluación determinista reutilizada de Spec 001 | RF-04, RF-05, RNF-03 |
| Servicios | Crear/leer/editar/eliminar perfil, CRUD/listado de ofertas y evaluación vigente | RF-01, RF-02, RF-04, RF-05, RF-10 |
| Puertos | Contratos de repositorio de perfil/ofertas y migración | RF-07, RF-08, RF-09 |
| Infraestructura SQLAlchemy | Persistencia SQLite y transacciones; modelos que no contienen reglas de negocio | RF-01, RF-02, RF-03, RNF-04 |
| Migración JSON | Lectura de datos existentes, importación atómica e idempotente | RF-07, RF-08, RF-09 |
| API FastAPI | CRUD REST, evaluación y errores HTTP; escucha solo en `127.0.0.1` | RF-01, RF-02, RF-04, RF-06, RNF-02 |
| CLI | Comandos equivalentes a perfil, ofertas y evaluación | RF-01, RF-02, RF-06 |

## Modelo de datos previsto

- Perfil único: identificador técnico fijo, campos profesionales existentes y fecha de actualización.
- Oferta: identificador estable, URL original, fuente, texto, fecha de captura y campos normalizados.
- La procedencia y la URL original no se modifican en operaciones de edición.
- No se crea tabla de historial de evaluación.
- Una tabla o marcador de migración permite confirmar que los archivos JSON fueron importados correctamente una sola vez.

## Algoritmo de migración

```
function migrar_si_corresponde(data_dir, repositorios, imports_json):
    si existe marcador de migración completada:
        retornar sin cambios

    validar archivos JSON sin mutarlos
    iniciar transacción de base de datos
    leer perfil si existe
    leer ofertas si existen
    validar duplicados por URL canónica
    escribir perfil y ofertas de forma única
    marcar migración completada
    confirmar transacción

    si ocurre cualquier error:
        revertir toda la transacción
        conservar archivos JSON originales
        retornar error sin cambiar el estado importado
```

La migración usa URL normalizada como clave natural y mantiene el identificador original solo si no entra en conflicto. Una oferta duplicada no reemplaza ni modifica el registro existente.

## Casos de uso previstos

- Perfil: `create_or_update_profile`, `get_profile`, `delete_profile`.
- Oferta: `create_offer`, `list_offers`, `get_offer`, `update_offer`, `delete_offer`, `evaluate_offer`.
- Migración: `migrate_legacy_json_if_needed`.
- Todos reciben dependencias mediante constructor o parámetros, sin servicios globales con estado oculto.

## API prevista

- CRUD de perfil y ofertas; evaluación de una oferta existente.
- Respuestas compatibles con el resultado actual de `evaluar_oferta`.
- Errores previsibles para ausencia de perfil, oferta inexistente y datos inválidos.
- Configuración local por defecto en:
  - directorio `%LOCALAPPDATA%/JobHunterAgent` en Windows;
  - mismo nombre de aplicación como directorio local configurado en otros sistemas;
- `uvicorn` o el arranque equivalente se enlaza a `127.0.0.1`.
- CORS cerrado o limitado al origen local; sin despliegue público.

## CLI prevista

- Conserva `profile set/show/delete` y `offer add/evaluate`.
- Añade operaciones equivalentes a CRUD: listar, consultar, editar y borrar ofertas.
- Usa los mismos servicios y repositorios que la API.
- No reimplementa validaciones ni reglas de evaluación en la presentación.

## Persistencia SQLAlchemy 2

- Motor SQLite creado con ruta fuera del repositorio configurada por servicio de aplicación.
- Pruebas usan `sqlite:///:memory:` o un archivo temporal.
- `create_all` queda limitado al arranque inicial; Alembic puede justificarse en una tarea posterior solo si la migración de esquema lo requiere.
- Cada operación de escritura se ejecuta dentro de una transacción; errores revierten cambios.
- SQLite no se añade al `.gitignore` solo por configuración local: el `.gitignore` debe seguir excluyendo `*.db`, `*.sqlite*` y datos locales.

## Decisiones justificadas

- **Dominio Python puro:** conserva las reglas deterministas desacopladas de infraestructura. Alternativa: lógica dentro de SQLAlchemy/FastAPI, descartada por acoplamiento y dificultad de prueba.
- **Puertos y adaptadores:** permite SQLite temporal, fakes y migración incremental. Alternativa: servicios que usan SQLAlchemy directamente, descartada por romper sustitución y tests rápidos.
- **SQLAlchemy 2:** coincide con el stack aprobado y aporta transacciones atómicas. Alternativa: SQLite mediante `sqlite3`, descartada por duplicar el mapeo y alejarse del patrón modular acordado.
- **Migración primero/una sola vez:** evita pérdida al actualizar desde JSON. Alternativa: pedir reintroducción manual, descartada por RF-07.
- **Sin historial de evaluación:** coincide con RF-05 y evita tablas innecesarias. Alternativa: guardar snapshots, descartada por fuera de alcance.
- **API y CLI sobre los mismos servicios:** garantiza RF-06. Alternativa: lógica separada, descartada por deriva de resultados.
- **Sin red en tests:** evita dependencias externas y datos reales. Alternativa: servidor real en cada test, descartada por lentitud y fragilidad.
- **Datos fuera de OneDrive/repo:** cumple privacidad. Alternativa: ubicación configurable dentro del repo, descartada por RNF-01.

## Estrategia de pruebas

- Tests unitarios con fakes de repositorio y reloj fijo.
- Tests de dominio para RF-01 a RF-06 donde aplique, incluyendo perfil ausente y resultado sin historial.
- Tests de infraestructura SQLAlchemy con SQLite temporal o en memoria.
- Tests de migración con `tmp_path`, JSON válidos, JSON inválidos y reinicio posterior.
- Tests API con `TestClient` y motor temporal; no se abre puerto ni se usa red externa.
- Tests CLI invocando la aplicación con directorio temporal y verificando paridad con API.
- Pruebas de seguridad de ruta: base SQLite no dentro del repositorio por defecto.
- Pruebas de bind: configuración de aplicación restringida a `127.0.0.1`.
- Cobertura objetivo: ≥90 % dominio y ≥80 % global.

## Mapeo RF

| Parte del plan | RF |
|---|---|
| Dominio y evaluación | RF-04, RF-05, RNF-03 |
| Servicios de perfil | RF-01, RF-10 |
| Servicios y repositorio de ofertas | RF-02, RF-03 |
| API y CLI | RF-01, RF-02, RF-04, RF-06 |
| Migración JSON | RF-07, RF-08, RF-09 |
| Transacciones SQLAlchemy | RF-01, RF-02, RF-03, RNF-04 |
| Ruta local y bind local | RF-07, RNF-01, RNF-02 |
