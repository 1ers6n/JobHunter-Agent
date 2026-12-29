# Tareas — Spec 001 Perfil profesional y evaluación determinista

- [x] **T1. Crear estructura de carpetas y `evaluator.py`.** RF-06.
  - Hecho cuando: existe `specs/001-perfil-evaluacion-manual/evaluator.py` vacío o con stubs.

- [x] **T2. Implementar `detectar_incompatibilidad_excluyente(oferta, perfil)`.** RF-03.
  - Hecho cuando: `pytest` pasa con casos de idioma, país y experiencia obligatoria.

- [x] **T3. Implementar `calcular_puntuacion(oferta, perfil)`.** RF-04.
  - Hecho cuando: `pytest` pasa con casos de idioma, país, experiencia y tecnología.

- [x] **T4. Crear `tests/test_evaluator.py` con fixtures.** RF-03, RF-04.
  - Hecho cuando: `uv run pytest` pasa en verde y cubre los RF listados.

- [x] **T5. Implementar CLI mínima (`cli.py`) para capturar perfil y oferta manual.** RF-01, RF-02.
  - Hecho cuando: se puede crear/editar un perfil y capturar una oferta desde línea de comandos sin errores.

- [x] **T6. Agregar tests de CLI con `pytest`.** RF-01, RF-02.
  - Hecho cuando: tests de CLI pasan y `pytest` cubre la lógica de entrada.

- [x] **T7. Validar RF por RF con `uv run pytest`.** RF-01..RF-06.
  - Hecho cuando: cada RF tiene al menos un test automatizado o verificación documentada.
  - Verificado el 2026-12-29 con `python -m pytest` (27 tests en verde; `uv` no instalado), CLI como subproceso real (13/13 checks PASS con UTF-8) y mapeo RF → test en `spec.md`.

- [x] **T8. Actualizar `MEMORY.md` con estado y próximos pasos.**
  - Hecho cuando: `MEMORY.md` refleja tareas completadas y siguiente paso.

- [x] **T9. Añadir desglose de motivos y carencias a la evaluación (RF-04).**
  - Hecho cuando: `desglosar_puntuacion` devuelve `score`, `reasons` (puntos por bloque) y `gaps`; `offer evaluate` los muestra; tests en verde.

- [x] **T10. Implementar reglas de datos insuficientes, país ausente/remoto y penalización de campos unknown.** RF-04, RF-07, RF-08, RF-09, RF-10, RF-11.
  - Hecho cuando: primero tests en rojo y luego `pytest` en verde cubren: descarte por `"Información insuficiente para evaluar"`; oferta remota sin país compatible con `manual_review_priority: true` y ubicación 5/10; oferta sin país no remota con ubicación 0/10; penalizaciones 20/40, 10/20 y 10/20; advertencia de posible oferta de baja calidad o falsa con ≥2 datos ausentes; CLI `--modalidad` y salida con `manual_review_priority`.
  - Verificado el 2026-12-29: 42 tests pasan; campos opcionales no capturados permanecen como `None`/lista vacía; aviso de baja calidad no se duplica.

- [x] **T11. Validar RF-07 a RF-11 y actualizar cierre del cambio.** RF-04, RF-07..RF-11.
  - Hecho cuando: verificación real de CLI como subproceso, validación RF por RF actualizada en `spec.md` (estado `implementada`), `MEMORY.md` actualizado y `pytest` en verde.
  - Verificado el 2026-12-29: `python -m pytest specs/001-perfil-evaluacion-manual/tests/ -q` → 42 passed; subproceso real confirmó prioridad manual remota, descarte por información insuficiente y UTF-8.
