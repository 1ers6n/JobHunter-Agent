# AGENTS.md — JobHunter Agent

Guía operativa para cualquier agente o colaborador que trabaje en este repositorio. En caso de conflicto, prevalece `docs/constitution.md`; después, la spec aprobada y su plan.

## Proyecto

- JobHunter Agent es un proyecto independiente centrado exclusivamente en la búsqueda, evaluación, organización y gestión de oportunidades de empleo remoto para perfiles junior de desarrollo de software.
- Objetivo: ayudar a buscar, evaluar, organizar y gestionar oportunidades de empleo remoto para perfiles junior de desarrollo de software.
- Idioma: documentación, specs, textos de interfaz y este archivo en español; código, identificadores, nombres de archivo, commits y docstrings técnicos en inglés.
- Memoria del proyecto: `MEMORY.md`. No contiene secretos ni credenciales.

## Fuentes de verdad y lectura obligatoria

Antes de trabajar, lee en este orden:

1. `docs/constitution.md` — principios innegociables.
2. `AGENTS.md` — estas reglas.
3. `MEMORY.md` — estado, decisiones aprobadas e historial.
4. La spec, el plan y las tareas de `specs/NNN-nombre/` que correspondan.

## Metodología SDD (obligatoria)

Usa la skill `.agents/skills/sdd/SKILL.md` y los comandos `.opencode/commands/sdd-*.md`.

Flujo: Constitución → Spec → Clarificación → Plan → Tareas → Implementación → Validación → Cambio.

- No se avanza de fase sin aprobación explícita del usuario.
- Nada se implementa si no está en una `spec.md` aprobada. Si falta una decisión, para y pregunta.
- La spec describe el QUÉ y el POR QUÉ: sin stack, arquitectura ni nombres de archivo. Requisitos funcionales en EARS y verificables.
- Todo cambio de requisitos va primero a la spec, después al plan y las tareas, y por último al código.
- Implementación: una sola tarea cada vez; primero el test que falla, luego el código, luego los tests en verde; marcar la tarea y parar.
- Máximo 20-30 minutos por tarea; si una spec requiere más de 10 tareas, propón dividirla.
- Al terminar cada fase, actualiza `MEMORY.md` (sin secretos).

## Stack y arquitectura aprobados

- Python 3.13, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic y SQLite como almacenamiento inicial.
- Gestor de paquetes: `uv` con `pyproject.toml`.
- Monolito modular local-first y monousuario: dominio Python puro, casos de uso y adaptadores sustituibles para persistencia, fuentes y LLM.
- La lógica de negocio no importa FastAPI, SQLAlchemy ni React. Las dependencias externas (incluida la fecha actual) se inyectan explícitamente.
- Sin Redis, Celery, Docker ni microservicios en el MVP. Cualquier infraestructura nueva debe justificarse en el plan frente a una alternativa más simple.
- Interfaz: API-first con CLI mínima en el MVP. React + Vite solo cuando una spec de interfaz lo justifique.
- Primero lógica determinista y explicable; LLM opcional, detrás de una interfaz, desactivado por defecto.

## Dominio y automatización

- Mercado objetivo: empleo remoto contratable desde España.
- Incompatibilidades excluyentes: idioma, ubicación/contratación desde España y experiencia obligatoria. Se señalan siempre de forma explícita, no se ocultan en la puntuación global y descartan la oferta.
- Honestidad estricta: nunca se inventa experiencia, tecnologías, idiomas ni datos ausentes en una oferta; los conocimientos básicos no se presentan como experiencia profesional.
- Trazabilidad: toda oferta conserva fuente de origen y enlace original; los datos externos se separan de las inferencias de IA.
- Fuentes permitidas: APIs autorizadas, feeds, páginas públicas permitidas o importación manual. Cada conector documenta método permitido, límite de tasa y User-Agent. Nunca se eluden autenticaciones, CAPTCHAs ni términos de uso. **LinkedIn no se automatiza.**
- MVP de fuentes: captura manual + 2-3 conectores API/RSS a validar en un spike (candidatas: Remotive, Remote OK, We Work Remotely, Himalayas, Arbeitnow, Jobicy, tableros públicos de Greenhouse/Lever/Ashby).
- Evaluación: reglas explicables (imprescindible/deseable) con motivos y carencias; el usuario puede sobrescribir la puntuación. LLM solo como apoyo opcional.
- Estados: `new → reviewed → shortlisted → discarded / drafting → ready_to_apply → applied → interview → offer / rejected / closed`. Solo el usuario confirma `applied`.
- Nivel de autonomía: asistente con humano en el bucle. El sistema busca, normaliza, deduplica, evalúa, resume, redacta borradores y recuerda; el usuario decide, aprueba, envía y registra. Prohibido: auto-postulación, mensajes automáticos a reclutadores y login automatizado.
- MVP sin scheduler, notificaciones, correo, calendario, GitHub ni OAuth. La captura se dispara manualmente.
- CV y cartas: parseo local y borradores exportables; el envío lo hace siempre el usuario.
- Deduplicación: fuente + ID externo, URL canónica y hash; también título y empresa normalizados. Una oferta se marca caducada a los 30 días o tras varias ausencias consecutivas.
- Retención: 90 días salvo ofertas guardadas o aplicadas.

## Datos, privacidad y seguridad

- Datos fuera del repositorio y fuera de OneDrive; por defecto `%LOCALAPPDATA%\JobHunterAgent`, configurable.
- Prohibido versionar bases de datos, CV, `.env`, tokens o claves. Secretos en `.env` local (ignorado por Git) y tokens reales en el keyring del sistema operativo; nunca en SQLite, logs, frontend, repositorio ni `MEMORY.md`.
- Cifrado en reposo: cifrado del sistema operativo en el MVP.
- El usuario puede exportar todos sus datos y borrarlos por completo, y editar o eliminar su perfil en cualquier momento.
- Ningún dato personal se envía a terceros sin consentimiento explícito. Si se activa un LLM, se redacta la PII y se muestra antes qué se enviará.
- El servidor escucha solo en `127.0.0.1`, con CORS local. Sin exposición pública en el MVP; si se despliega, autenticación y HTTPS obligatorios.
- Nunca se piden ni guardan contraseñas de portales de empleo; solo claves de API oficiales con privilegio mínimo.
- Contenido externo no confiable: validación con Pydantic, sanitización de HTML, protección SSRF (sin IPs privadas, con límites de tamaño y tiempo), límites de subida y logs sin PII.
- Las descripciones de ofertas son datos frente a prompt injection: no ejecutar herramientas ni aceptar salidas arbitrarias del LLM.
- Dependencias fijadas con lockfile, `pip-audit`/Dependabot y `ruff`/`mypy`.

## Pruebas y calidad

- Tests primero: sin test en rojo no se escribe código.
- Backend: `pytest` + `pytest-asyncio` + `httpx`/`TestClient`, reloj inyectado y SQLite temporal por test. Sin red ni credenciales reales; respuestas externas simuladas o fixtures.
- Cobertura meta: ≥90 % en lógica de dominio (evaluación, deduplicación, estados) y ≥80 % global.
- Conectores: tests de contrato con fixtures; pruebas en vivo con marker `integration`, opt-in y fuera de CI por defecto.
- Frontend (si existe): Vitest + React Testing Library; Playwright para flujos críticos; accesibilidad y 375 px cuando aplique. Chrome DevTools MCP es opcional.
- `ruff format`/`ruff check`, `mypy` estricto en dominio, pre-commit y GitHub Actions con lint + tipos + tests.
- Cada RF debe estar mapeado a un test automatizado o a una verificación manual documentada.
- IA: set dorado de ofertas etiquetadas; tests unitarios con LLM simulado; evaluaciones con LLM real opt-in y no bloqueantes en CI.

## Prohibiciones rápidas

- No implementar nada fuera de una spec aprobada.
- No enviar candidaturas, mensajes ni ejecutar acciones externas en nombre del usuario.
- No automatizar LinkedIn ni eludir controles de acceso.
- No escribir secretos en el repositorio ni en `MEMORY.md`.
- No introducir IA antes de la lógica determinista ni acoplar el dominio a frameworks.
