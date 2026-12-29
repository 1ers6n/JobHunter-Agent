# Tareas — Spec 002 Persistencia y gestión local de perfiles y ofertas

- [x] **T1. Preparar estructura Python y dependencias mínimas.** RNF-03.
  - Hecho cuando: existe `pyproject.toml` con Python 3.13, pytest, FastAPI, Pydantic, SQLAlchemy 2 y configuración básica; el paquete vacío puede instalarse sin iniciar servicios ni tocar datos reales.
  - Verificado el 2026-12-29: test rojo inicial (2 fallos por `pyproject.toml`/paquete ausentes), test verde posterior (2/2); suite completa `python -m pytest -q` → 44 passed.

- [x] **T2. Crear contratos puros de perfil, oferta y repositorios.** RF-01, RF-02, RF-03.
  - Hecho cuando: test unitario falla por clases/protocolos ausentes y pasa después; dominio no importa FastAPI, SQLAlchemy, Pydantic, HTTP, variables de entorno ni disco.
  - Verificado el 2026-12-29: test rojo inicial (3 módulos/contratos ausentes), test verde posterior (3/3); suite completa `python -m pytest -q` → 47 passed.

- [x] **T3. Migrar la evaluación determinista a dominio puro.** RF-04, RF-05, RNF-03.
  - Hecho cuando: test primero falla y luego pasa con oferta/perfil de entrada puramente inmutables; devuelve el mismo resultado de Spec 001 y no crea ni devuelve historial; no importa frameworks.
  - Verificado el 2026-12-29: test rojo inicial (4 fallos por `job_hunter.domain.evaluation` ausente), test verde posterior (4/4); suite completa `python -m pytest -q` → 51 passed.

- [x] **T4. Implementar casos de uso de perfil con repositorio falso.** RF-01.
  - Hecho cuando: tests primero en rojo cubren crear/actualizar, consultar, eliminar y perfil ausente; el borrado de perfil conserva ofertas mediante el modelo de dependencias.
  - Verificado el 2026-12-29: test rojo inicial (3 fallos por `job_hunter.services` ausente), test verde posterior (3/3); suite completa `python -m pytest -q` → 54 passed.

- [x] **T5. Implementar casos de uso CRUD/listado de ofertas con repositorio falso.** RF-02, RF-03.
  - Hecho cuando: tests fallan primero y pasan para crear, listar, consultar, editar y borrar; edición conserva fuente y URL original; oferta inexistente devuelve el error esperado.
  - Verificado el 2026-12-29: test rojo inicial (3 fallos por `job_hunter.services.offer` ausente), test verde posterior (3/3); suite completa `python -m pytest -q` → 57 passed.

- [x] **T6. Implementar caso de uso de evaluación vigente.** RF-04, RF-05, RF-10.
  - Hecho cuando: tests primero fallan y luego pasan: perfil ausente devuelve error; perfil vigente y oferta vigente generan evaluación; repetir recalcula y no persiste resultado.
  - Verificado el 2026-12-29: test rojo inicial (3 fallos por `job_hunter.services.evaluation` ausente), test verde posterior (3/3); suite completa `python -m pytest -q` → 60 passed.

- [x] **T7. Configurar SQLAlchemy 2 y modelo SQLite temporal.** RF-01, RF-02, RF-03, RNF-04.
  - Hecho cuando: test con SQLite en memoria/temp_path crea tablas, persiste y consulta entidades; una operación fallida revierte la transacción; ningún archivo de prueba se crea dentro del repositorio.
  - Verificado el 2026-12-29: tras instalar las dependencias declaradas, test rojo inicial (módulo `job_hunter.infrastructure.sqlite` ausente), test verde posterior (1/1); suite completa `python -m pytest -q` → 61 passed.

- [x] **T8. Implementar repositorios SQLAlchemy de perfil y ofertas.** RF-01, RF-02, RF-03, RNF-04.
  - Hecho cuando: tests de infraestructura primero fallan y luego pasan para alta, consulta, actualización, eliminación y conservación de oferta; las ofertas se identifican sin modificar fuente/URL al editar.
  - Verificado el 2026-12-29: test rojo inicial (2 fallos por `sqlalchemy_repositories` ausente), test verde posterior (2/2); suite completa `python -m pytest -q` → 63 passed.

- [x] **T9. Implementar lectura segura de los JSON de Spec 001.** RF-07, RF-08.
  - Hecho cuando: tests con `tmp_path` cubren perfil/ofertas válidos, archivo ausente y JSON inválido; los archivos originales no se alteran y cualquier dato inválido se informa sin importación parcial.
  - Verificado el 2026-12-29: test rojo inicial (3 fallos por `legacy_json` ausente), test verde posterior (3/3); suite completa `python -m pytest -q` → 66 passed.

- [x] **T10. Implementar migración automática y idempotente a SQLite.** RF-07, RF-08, RF-09.
  - Hecho cuando: test primero falla y luego pasa para primera importación, reinicio posterior, migración interrumpida y JSON inválido; los archivos fuente permanecen intactos y no se crean duplicados ni estado parcial.
  - Verificado el 2026-12-29: test rojo inicial (3 fallos por `legacy_migration` ausente), test verde posterior (3/3); suite completa `python -m pytest -q` → 69 passed.

- [x] **T11. Exponer perfil y ofertas en API local.** RF-01, RF-02, RF-06, RNF-02.
  - Hecho cuando: tests `TestClient` pasan para perfil y CRUD; el arranque está limitado por configuración a `127.0.0.1`; se validan entrada Pydantic y errores predecibles sin abrir un puerto real.
  - Verificado el 2026-12-29: test rojo inicial (2 fallos por `job_hunter.api` ausente), test verde posterior (2/2); suite completa `python -m pytest -q` → 71 passed; permanece una advertencia de Starlette/FastAPI sobre `TestClient`.

- [x] **T12. Exponer evaluación en API y aplicar reglas vigentes.** RF-04, RF-05, RF-06, RF-10.
  - Hecho cuando: test HTTP primero falla y luego pasa para evaluación sin perfil, evaluación compatible/descartada y nueva evaluación tras cambiar perfil; ninguna tabla/registro recibe el resultado.
  - Verificado el 2026-12-29: test rojo inicial (3 fallos por endpoint `/evaluate` ausente), test verde posterior (3/3); suite completa `python -m pytest -q` → 74 passed.

- [x] **T13. Extender la CLI con perfil y CRUD equivalente a API.** RF-01, RF-02, RF-06.
  - Hecho cuando: tests invocan los comandos en `tmp_path` y pasan para perfil, alta/listado/consulta/edición/borrado y evaluación; los mismos datos producen los mismos resultados que API.
  - Verificado el 2026-12-29: test rojo inicial (2 fallos por `job_hunter.cli` ausente), test verde posterior (2/2); suite completa `python -m pytest -q` → 76 passed.

- [x] **T14. Configurar ubicación local fuera del repo y arranque 127.0.0.1.** RNF-01, RNF-02.
  - Hecho cuando: test de configuración verifica `%LOCALAPPDATA%/JobHunterAgent` por defecto y rechaza rutas dentro del repositorio por defecto; el bind declarado es `127.0.0.1` y la suite puede usar ruta temporal en pruebas.
  - Verificado el 2026-12-29: test rojo inicial (4 fallos por configuración/bind ausentes), test verde posterior (4/4); suite completa `python -m pytest -q` → 80 passed.

- [x] **T15. Ejecutar validación final de la Spec 002.** RF-01..RF-10, RNF-01..RNF-04.
  - Hecho cuando: pytest pasa sin red ni credenciales, la suite cubre migración y consistencia API/CLI, SQLite temporal funciona fuera del repo en pruebas, cobertura cumple objetivos o las excepciones están documentadas, y `ruff`/`mypy` pasan si quedaron configurados en T1.
  - Verificado el 2026-12-29: test de consistencia API/CLI y ausencia de historial pasa; suite completa `python -m pytest -q` → 82 passed. Persisten solo la advertencia de Starlette/FastAPI sobre `TestClient` y la excepción documentada de cobertura/ruff/mypy no ejecutados por T15.
