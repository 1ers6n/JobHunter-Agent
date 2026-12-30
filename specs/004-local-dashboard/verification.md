# Verificación manual — Spec 004 Dashboard local

Fecha: 2026-12-30

## Entorno

- Navegador: Microsoft Edge 159 headless vía CDP (sin Playwright ni dependencias nuevas).
- Servidor: FastAPI local en `127.0.0.1` con SQLite temporal; no se usaron datos locales del usuario.
- Ejecución: script E2E en `%TEMP%` con comprobaciones sobre el DOM real y capturas de pantalla.
- Resultado: 58/58 comprobaciones en verde.

## Flujos comprobados

- Perfil: estado sin guardar, guardado `PUT /profile`, error 422 visible con código y detalle, datos conservados y perfil persistido tras recarga.
- Ingesta: preview sin persistencia, campos extraídos, `unknown`, advertencias, edición que invalida la preview e importación confirmada.
- Ofertas: listado, detalle con texto original separado de campos inferidos, duplicado sin crear otra oferta, borrado con confirmación visible/cancelación y borrado solo de la seleccionada.
- Evaluación: error 400 sin perfil, resultado compatible con score y motivos, descartada por información insuficiente con `score=null`, desglose de cinco bloques con puntos/máximos, carencias, advertencias y prioridad de revisión manual.
- Errores: 400, 404 y 422 muestran código HTTP y detalle en la UI sin borrar entradas.
- Red/consola: sin peticiones remotas, sin errores de red, sin excepciones JS ni errores de consola.

## Responsive a 375 px

- Viewport real de 375 px con emulación móvil.
- Sin overflow horizontal y sin elementos visibles fuera del viewport.
- Layout de una columna para el workspace y dos columnas para el desglose de evaluación.
- Confirmación de borrado y controles dentro del ancho de 375 px, con altura mínima táctil.
- Foco de teclado visible al tabular.
- Capturas revisadas visualmente en escritorio y móvil: sin solapamientos ni cortes.

## Repetición

El script E2E y las capturas se generan en `%TEMP%\opencode\dashboard-e2e-<timestamp>\` (`report.json`, `dashboard-desktop-full.png`, `dashboard-375-top.png`, `dashboard-375-full.png`). La verificación no forma parte de la suite `pytest` porque usa un navegador local; la suite cubre contratos, estáticos y reglas de la UI sin red.
