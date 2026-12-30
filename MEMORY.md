# MEMORY.md — JobHunter Agent

Memoria independiente de JobHunter Agent. No contiene secretos ni credenciales. Se actualiza al terminar cada fase SDD.

## Identidad

- **Proyecto:** JobHunter Agent.
- **Objetivo:** agente inteligente que ayude a buscar, evaluar, organizar y gestionar oportunidades de empleo remoto para perfiles junior de desarrollo de software.
- **Alcance:** proyecto independiente centrado exclusivamente en JobHunter Agent.
- **Idioma:** documentación, specs y textos de interfaz en español; código, identificadores y commits en inglés.
- **Fecha de inicio:** 2026-12-28.

## Perfil inicial del candidato

- Estudiante de último año de Ingeniería Electrónica.
- Python y POO; Django y Django REST Framework.
- React básico; HTML, CSS y JavaScript básicos.
- Git y GitHub.
- Español; inglés B1.
- Sin experiencia comercial como desarrollador.
- Mercado objetivo: ofertas remotas contratables desde España o Colombia.

## Fase SDD actual

- **Spec 001:** implementada y validada (T1–T11 completadas; 42 tests en verde con `python -m pytest`; `uv` no está instalado; CLI real verificada como subproceso con UTF-8).
- **Constitución:** `docs/constitution.md` aprobada con 8 principios.
- **Specs:** `specs/001-perfil-evaluacion-manual/spec.md` aprobada el 2026-12-29 y actualizada a estado `implementada`; incluye mapeo RF → test y observaciones de validación.
- **Código:** `evaluator.py` y `cli.py` implementados; suite de Spec 001 con 42 tests en verde; `desglosar_puntuacion` devuelve `reasons` y `gaps`; RF-07 a RF-11 cerradas. Campos opcionales ausentes permanecen en `None` o lista vacía, y `educacion_obligatoria` solo es `true` con flag explícito.
- **Spec activa:** Spec 002 aprobada el 2026-12-29 (`specs/002-persistence-api/spec.md`). Decisiones: API + CLI, CRUD de ofertas en ambas interfaces, migración automática de datos anteriores y evaluación recalculada sin historial.
- **Fase actual:** Spec 004 implementada y validada (T1–T12 completadas). Suite final `139 passed`; Edge E2E 58/58; verificación 375 px documentada; sin cambios en dominio, servicios, infraestructura ni esquema SQLite.

## Decisiones aprobadas (2026-12-28)

### Constitución

- Honestidad estricta; trazabilidad total; transparencia en incompatibilidades; lógica pura y testeable; privacidad y control del usuario; legalidad en fuentes externas; simplicidad modular; disciplina SDD incremental.

### Arquitectura

- Local-first, monousuario, monolito modular; dominio Python puro desacoplado de FastAPI, SQLite y React.
- Python 3.13, FastAPI, Pydantic v2, SQLite + SQLAlchemy 2 + Alembic, `uv` y `pyproject.toml`.
- API-first con CLI mínima en el MVP; React + Vite después, solo si una spec de interfaz lo justifica.
- Sin Redis, Celery, Docker ni microservicios en el MVP.
- Lógica determinista y explicable primero; LLM opcional, intercambiable por proveedor y desactivado por defecto.

### Fuentes

- Solo APIs autorizadas, feeds, páginas públicas permitidas o importación manual; LinkedIn no se automatiza.
- MVP: captura manual + 2-3 conectores API/RSS a validar en un spike (Remotive, Remote OK, We Work Remotely, Himalayas, Arbeitnow, Jobicy, Greenhouse/Lever/Ashby).
- Deduplicación por fuente + ID externo, URL canónica y hash, y por título/empresa normalizados; caducidad a los 30 días o tras ausencias consecutivas.
- Cada conector documenta términos de uso, límite de tasa y User-Agent.

### Privacidad y almacenamiento

- Datos fuera del repositorio y fuera de OneDrive; por defecto `%LOCALAPPDATA%\JobHunterAgent` (configurable).
- Cifrado en reposo mediante el sistema operativo en el MVP.
- Exportación total en JSON y borrado total; retención de ofertas 90 días salvo guardadas o aplicadas; logs sin PII.
- Sin telemetría ni envío de datos personales a terceros sin consentimiento explícito.

### Integraciones y automatización

- Sin LLM, correo, calendario, GitHub, notificaciones ni OAuth en el MVP.
- CV y cartas: parseo local y borradores exportables; envía el usuario.
- Nivel asistente con humano en el bucle; prohibido auto-postular, mensajes automáticos y login automatizado.
- Captura manual en el MVP; scheduler local más adelante.
- Evaluación por reglas explicables; el usuario puede sobrescribirla.
- Estados: `new → reviewed → shortlisted → discarded / drafting → ready_to_apply → applied → interview → offer / rejected / closed`. Solo el usuario confirma `applied`.
- Pipeline determinista; IA opcional después.

### Seguridad

- Secretos en `.env` local + keyring del SO; nunca en repositorio, SQLite, logs, frontend ni `MEMORY.md`.
- Escucha solo en `127.0.0.1` con CORS local; autenticación + HTTPS si se despliega.
- Sin contraseñas de portales; solo claves API oficiales con privilegio mínimo.
- Pydantic, sanitización HTML, protección SSRF, límites de subida y defensa frente a prompt injection.
- Lockfile, `pip-audit`/Dependabot, `ruff`, `mypy` y pre-commit.

### Pruebas y validación

- `pytest` + `pytest-asyncio` + `httpx`/`TestClient`; sin red; reloj inyectado; SQLite temporal.
- Cobertura meta: ≥90 % dominio, ≥80 % global.
- Conectores con fixtures; pruebas en vivo con marker `integration` fuera de CI.
- Frontend si existe: Vitest + React Testing Library + Playwright; Chrome DevTools opcional.
- `ruff` + `mypy` + pre-commit + GitHub Actions (lint, tipos, tests).
- Trazabilidad RF → test o verificación manual documentada.
- Set dorado de ofertas; LLM simulado en tests; evaluaciones reales opt-in.

### Adaptación SDD

- Skill `sdd` corregida (frontmatter YAML) y adaptada a Python/`pytest`.
- Comandos `sdd-constitution` (8 principios), `sdd-plan`, `sdd-implement` y `sdd-validate` actualizados.
- Skills y referencias heredadas que no aplican al dominio de JobHunter Agent retiradas.

## Herramientas y pendientes

- Entorno verificado: Python 3.13.7 y Git instalados; `uv` no está instalado; repositorio inicializado con commit `d34ed63`.
- Pendiente: preparar `uv`/`pyproject.toml` según el plan aprobado de la Spec 002 y validar en spike las fuentes concretas.
- No hay secretos en esta memoria.

## Historial de fases

- 2026-12-28 — Verificación inicial: SDD presente pero no operativa (frontmatter inválido, referencias a Node, documentos base ausentes).
- 2026-12-28 — Constitución: decisiones iniciales aprobadas; constitución de 8 principios aprobada y guardada; documentación base creada; SDD adaptada a Python.
- 2026-12-29 — Spec 001 cerrada: T1–T8 completadas; evaluador determinista, CLI mínima y 23 tests en verde con `python -m pytest`; validación RF documentada en `spec.md` (observaciones: extracción por regex no implementada, desglose de motivos/carencias pendiente y cobertura numérica sin medir).
- 2026-12-29 — Cambio T9 (RF-04): añadido `desglosar_puntuacion` con `reasons` (puntos por bloque) y `gaps` (carencias); `offer evaluate` los muestra; 27 tests en verde con `python -m pytest`.
- 2026-12-29 — Revalidación final T7/T8 y cierre de Spec 001: 27/27 tests en verde con `python -m pytest`; CLI real como subproceso 13/13 PASS (imports, rutas, UTF-8/acentos, códigos de salida, re-evaluación y desglose RF-04).
- 2026-12-29 — Cierre T10/T11 de Spec 001: RF-07 a RF-11 implementadas; defaults opcionales verificados como `None`/listas vacías (incluido `educacion_obligatoria=None` sin flag); una advertencia de calidad sin duplicados; 42 tests pasan y subproceso real comprueba UTF-8, oferta remota y oferta insuficiente.
- 2026-12-29 — Spec 002 aprobada en borrador funcional: API y CLI coexistentes, CRUD de ofertas en ambas, migración automática e idempotente de datos JSON y evaluación recalculada sin historial. Plan y tareas aprobados; T1 a T15 completadas con flujo TDD; cierre final `82 passed`.
- 2026-12-30 — Spec 003 iniciada: T1 completada con contratos puros inmutables de parsing (`ParsedOffer`, `PreviewResult`); suite final `85 passed`.
- 2026-12-30 — T2 completada: normalización determinista de texto, rechazo de HTML activo y tratamiento de prompt injection como datos; suite final `89 passed`.
- 2026-12-30 — T3 completada: extracción explícita de título y empresa por etiquetas reconocidas, sin inferencias; suite final `92 passed`.
- 2026-12-30 — T4 completada: extracción determinista de remote/hybrid/onsite y país/código explícito; suite final `96 passed`.
- 2026-12-30 — T5 completada: extracción de salario/rango/moneda sin conversión ni inferencia de periodo; suite final `100 passed`.
- 2026-12-30 — T6–T14 completadas: catálogo de skills, idioma/experiencia, formación, parser integrado, preview/import, API, CLI, aislamiento de scoring y validación final; suite final `119 passed`.
- 2026-12-30 — Spec 004 T1 completada: ruta `/`, activos locales CSS/JS y conservación de `/docs` `/redoc`; suite final `121 passed`.
- 2026-12-30 — Spec 004 T2 completada: formulario de perfil editable con GET/PUT `/profile` y conservación de datos ante errores; suite final `123 passed`.
- 2026-12-30 — Spec 004 T3 completada: preview con `/offers/preview`, render de campos/unknown/warnings, errores 4xx/5xx claros y sin persistencia; suite final `125 passed`.
- 2026-12-30 — Spec 004 T4 completada: confirmación de importación, detección de duplicado, errores 4xx/5xx y recarga del listado; suite final `127 passed`.
- 2026-12-30 — Spec 004 T5 completada: listado, detalle y separación texto original/campos inferidos con errores 4xx/5xx; suite final `129 passed`.
- 2026-12-30 — Spec 004 T6 completada: borrado confirmado de la oferta seleccionada y actualización del listado; suite final `131 passed`.
- 2026-12-30 — Spec 004 T7 completada: evaluación real con incompatibilidad/score/motivos, error sin perfil visible y sin historial; suite final `133 passed`.
- 2026-12-30 — Spec 004 T8 completada: cinco bloques de desglose, carencias, advertencias y prioridad de revisión manual; suite final `135 passed`; Edge E2E 58/58 incluyendo 375 px.
- 2026-12-30 — Spec 004 T9 completada: estado de carga de ofertas, accesibilidad básica y renderizado seguro verificados; suite final `136 passed`.
- 2026-12-30 — Spec 004 T10 completada: offline, responsive 375 px y verificación manual documentada; suite final `137 passed`; Edge E2E 58/58.
- 2026-12-30 — Spec 004 T11 completada: test de integración completo con perfil, preview/import, listado, evaluación y borrado sobre SQLite temporal; suite final `139 passed`.
- 2026-12-30 — Spec 004 T12 completada: validación final con `139 passed`, `node --check` y `git diff --check` correctos, host `127.0.0.1`, `/docs`, `/redoc` y `/openapi.json` operativos, CLI cubierta por la suite; Spec 004 marcada como implementada.
