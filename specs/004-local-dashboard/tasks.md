# Tareas — Spec 004 Dashboard web local

- **Criterio transversal T3–T7:** toda respuesta HTTP 4xx/5xx debe mostrar un mensaje claro en la UI con el código y el detalle disponible, sin borrar los datos introducidos por el usuario.

- [x] **T1. Preparar assets estáticos mínimos dentro de la API.** RF-01, RF-02, RNF-02.
  - Hecho cuando: test primero falla y luego pasa; existe la ruta `/`, HTML mínimo y archivos CSS/JS locales servidos sin CDN ni activos remotos.
  - Verificado el 2026-12-30: test rojo inicial (GET `/` 404), test verde posterior (2/2); suite completa `python -m pytest -q` → 121 passed.

- [x] **T2. Mostrar perfil y ejecutar consulta/actualización local.** RF-03, RF-04, RNF-08.
  - Hecho cuando: test primero falla y luego pasa; HTML/JS contiene llamadas GET/PUT `/profile`, muestra valores y conserva datos introducidos ante errores.
  - Verificado el 2026-12-30: test rojo inicial (`profile-form` ausente), test verde posterior (2/2); suite completa `python -m pytest -q` → 123 passed; `node --check` correcto.

- [x] **T3. Crear panel de ingesta y preview asistido.** RF-05, RF-06, RF-13, RF-15, RNF-07.
  - Hecho cuando: test primero falla y luego pasa; JS llama a `POST /offers/preview`, muestra campos/unknown/warnings y mensajes claros ante 4xx/5xx, conserva el texto y no permite persistir en preview.
  - Verificado el 2026-12-30: test rojo inicial (`offer-url` ausente), test verde posterior (2/2); suite completa `python -m pytest -q` → 125 passed; `node --check` correcto.

- [x] **T4. Añadir confirmación de importación y guardado.** RF-07, RF-15, RNF-07.
  - Hecho cuando: test primero falla y luego pasa; un botón de confirmación llama a `POST /offers/import`, muestra duplicado/existente y actualiza el listado.
  - Verificado el 2026-12-30: test rojo inicial (`import-offer` ausente), test verde posterior (2/2); suite completa `python -m pytest -q` → 127 passed; `node --check` correcto.

- [x] **T5. Añadir listado y detalle de ofertas.** RF-08, RF-09.
  - Hecho cuando: test primero falla y luego pasa; `GET /offers` alimenta el listado, `GET /offers/{id}` alimenta detalle y texto original/campos inferidos quedan separados.
  - Verificado el 2026-12-30: test rojo inicial (`offer-detail` ausente), test verde posterior (2/2); suite completa `python -m pytest -q` → 129 passed; `node --check` correcto.

- [x] **T6. Añadir borrado confirmado de ofertas.** RF-10, RNF-07.
  - Hecho cuando: test primero falla y luego pasa; confirmación visible antes de `DELETE /offers/{id}` y actualización del listado sin borrar otras ofertas.
  - Verificado el 2026-12-30: test rojo inicial (`request-delete-offer` ausente), test verde posterior (2/2); suite completa `python -m pytest -q` → 131 passed; `node --check` correcto.

- [x] **T7. Añadir evaluación en tiempo real.** RF-11, RF-12, RF-14.
  - Hecho cuando: test primero falla y luego pasa; JS llama a `POST /offers/{id}/evaluate` y muestra incompatibilidad/score/motivos sin persistencia.
  - Verificado el 2026-12-30: test rojo inicial (`evaluate-offer` ausente), test verde posterior (2/2); suite completa `python -m pytest -q` → 133 passed; `node --check` correcto.

- [x] **T8. Representar desglose 40/20/20/10/10 y warnings.** RF-12, RF-13, RF-14.
  - Hecho cuando: test primero falla y luego pasa; UI muestra cinco bloques con puntos/máximos, gaps, warnings y estado prioritario si corresponde.
  - Verificado el 2026-12-30: test rojo inicial (`evaluation-breakdown` ausente), test verde posterior (2/2); suite completa `python -m pytest -q` → 135 passed; `node --check` correcto; Edge E2E 58/58 con desglose en dos columnas a 375 px.

- [x] **T9. Implementar estados, errores y accesibilidad básica.** RF-15, RNF-03, RNF-04.
  - Hecho cuando: test primero falla y luego pasa; carga/vacío/error tienen texto, foco visible, etiquetas y `aria-live`; el contenido dinámico se escapa antes de renderizar.
  - Verificado el 2026-12-30: test rojo inicial (`Cargando ofertas…` ausente), test verde posterior (1/1); suite completa `python -m pytest -q` → 136 passed; `node --check` correcto.

- [x] **T10. Implementar diseño responsive y offline.** RF-01, RF-02, RNF-02, RNF-03.
  - Hecho cuando: test primero falla y luego pasa; CSS sin CDN ni fuentes remotas, layout funcional a 375 px y verificación manual documentada.
  - Verificado el 2026-12-30: test rojo inicial (`verification.md` ausente), test verde posterior (1/1); suite completa `python -m pytest -q` → 137 passed; Edge E2E 58/58; verificación documentada en `specs/004-local-dashboard/verification.md`.

- [x] **T11. Integrar dashboard con perfil/ofertas/evaluación reales.** RF-01..RF-16.
  - Hecho cuando: test `TestClient`/JS documentado falla primero y luego pasa con perfil, preview/import, listado/borrado y evaluación sobre SQLite temporal.
  - Verificado el 2026-12-30: añadido `tests/test_local_dashboard_api_integration.py`; pasó directamente (2/2) porque la integración ya estaba cubierta por T1–T10, sin cambios de producción; suite completa `python -m pytest -q` → 139 passed.

- [x] **T12. Validación final de Spec 004.** Todos los RF/RNF aplicables.
  - Hecho cuando: `python -m pytest` pasa sin red ni credenciales, `/`, `/docs`, `/redoc`, activos y flujos principales están cubiertos, y CLI/endpoints existentes siguen operativos.
  - Verificado el 2026-12-30: suite completa `python -m pytest -q` → 139 passed, `node --check` correcto, `git diff --check` sin errores, host `127.0.0.1`, rutas OpenAPI existentes y `/docs`, `/redoc`, `/openapi.json` 200; Edge E2E 58/58 y verificación 375 px documentada.
