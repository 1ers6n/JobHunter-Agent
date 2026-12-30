# Plan — Spec 004 Dashboard web local

Estado: aprobado

## Archivos previstos

- `src/job_hunter/api/app.py` — añadir `GET /` y montaje de activos estáticos locales.
- `src/job_hunter/api/static/index.html` — estructura semántica de perfil, ingestión, ofertas y evaluación.
- `src/job_hunter/api/static/styles.css` — diseño responsive 375 px, foco visible y estados de carga/error/vacío.
- `src/job_hunter/api/static/app.js` — llamadas Fetch a contratos existentes y renderizado determinista.
- `tests/test_local_dashboard.py` — HTML/CSS/JS servido, ruta `/`, activos locales y `/docs` `/redoc`.
- `tests/test_local_dashboard_api_integration.py` — perfil, preview/import, listado/detalle/borrado y evaluación desde el navegador/API simulado.

No se prevén cambios en `src/job_hunter/domain/`, `src/job_hunter/services/`, `src/job_hunter/ports/`, `src/job_hunter/infrastructure/` ni en el esquema SQLite.

## Límites de dependencia

- El dashboard es presentación sobre endpoints JSON existentes.
- `app.py` solo añade rutas estáticas y no duplica reglas de negocio.
- HTML/CSS/JS se sirven desde el paquete local; no usan CDN, imágenes remotas ni fuentes externas.
- JS usa `fetch` hacia rutas locales relativas.
- Pydantic, repositorios, parser y evaluación siguen perteneciendo a sus módulos actuales.
- No se modifica el scoring 40/20/20/10/10 ni se crea persistencia de evaluaciones.
- El bind permanece limitado a `127.0.0.1`.

## Estructura de interfaz

La página tendrá una sola vista navegable por secciones y sin framework:

1. Encabezado local con estado del servidor y atajo a documentación.
2. Perfil:
   - formulario PUT/GET `/profile`;
   - valores desconocidos representados sin inventar datos;
   - confirmación visual después de guardar.
3. Ingesta:
   - campo de texto y URL opcional;
   - preview mediante `POST /offers/preview`;
   - panel de campos unknown/warnings;
   - botón separado de confirmación para import/save.
4. Ofertas:
   - listado mediante `GET /offers`;
   - detalle mediante `GET /offers/{id}`;
   - borrado con confirmación visible;
   - evaluación mediante `POST /offers/{id}/evaluate`.
5. Evaluación:
   - resultado, incompatibilidad, score y prioridad;
   - cinco bloques fijos: tecnologías 40, experiencia 20, idiomas 20, ubicación 10, formación 10;
   - motivos, gaps y warnings.

## Diseño visual propuesto

- Paleta local propia: fondo oscuro azul petróleo, superficie azul-gris oscura, texto blanco hueso, acento ámbar para acciones y acento verde/rojo solo para estados semánticos.
- Tipografía: familias locales del sistema; sin fuentes web externas.
- Layout: escritorio con barra lateral compacta y área principal de trabajo; móvil con navegación superior y bloques apilados.
- Jerarquía: los datos actuales y el score activo ocupan el lugar principal; formularios secundario y tableados densos sin tarjetas repetitivas.
- Estados: borde/acento distinto para carga, vacío, éxito, advertencia y error.
- Accesibilidad: foco visible, `aria-live` para resultados, etiquetas explícitas, botones con nombres claros y contraste validable.
- Movimiento: mínimo y condicionado a `prefers-reduced-motion`.

## Contratos usados

- `GET /profile`
- `PUT /profile`
- `POST /offers/preview` (ya definido en Spec 003)
- `POST /offers/import` (ya definido en Spec 003)
- `GET /offers`
- `GET /offers/{offer_id}`
- `DELETE /offers/{offer_id}`
- `POST /offers/{offer_id}/evaluate`
- `GET /docs`
- `GET /redoc`

El plan no añade endpoints nuevos de dominio ni modifica respuestas existentes.

## Estrategia de interacción

- Preview:
  - deshabilita el botón Save hasta recibir resultado válido;
  - conserva el texto y URL;
  - muestra unknown/warnings;
  - Save requiere acción explícita.
- Importación:
  - muestra duplicado/existente cuando el backend devierta uno;
  - actualiza el listado tras éxito.
- Perfil:
  - carga valores actuales;
  - mantiene datos introducidos ante errores;
  - exige confirmación solo para cambios destructivos si aplique.
- Oferta:
  - selección actualiza detalle;
  - delete pide confirmación antes de Fetch;
  - evaluation reemplaza solo el panel de evaluación y no persiste el resultado.
- API fallida:
  - muestra mensaje textual claro con el código HTTP y el detalle recibido ante 4xx/5xx;
  - conserva formularios, texto y estado local sin decisión del usuario.

## Estructura de archivos estáticos

- `index.html`: estructura única, formularios y regiones semánticas.
- `styles.css`: tokens CSS locales, responsive, foco y estados semánticos.
- `app.js`: módulos simples de API, render y confirmación; sin frameworks ni almacenamiento externo.
- Los activos se sirven desde `FastAPI` con `StaticFiles`, usando ruta local del paquete.

## Seguridad local

- No renderizar HTML externo sin escapar; todo texto dinámico se convierte como texto seguro o se escapa antes de insertar.
- No usar `innerHTML` con contenido recibido de API/oferta.
- No agregar endpoints públicos ni CORS abierto.
- El bind sigue siendo `127.0.0.1`.
- No se almacenan secretos ni perfiles en localStorage por diseño.

## Estrategia de tests

- Test de `GET /`: 200, HTML con estructura principal y referencias a `/static/styles.css` `/static/app.js`.
- Test de `/docs` y `/redoc`: 200.
- Test de activos locales: 200, CSS/JS sin URLs remotas/CDN.
- Test responsive no puede medirse completamente con pytest; se documenta verificación manual 375 px.
- Test de integración API desde `TestClient` con perfil, oferta y evaluación en SQLite temporal.
- Test de preview: no persiste oferta antes de confirmar.
- Test de import: persiste una sola vez tras acción explícita.
- Test de delete: elimina solo la oferta seleccionada.
- Test de unknown/warnings: HTML/JS contiene renderizado de campos y advertencias, sin modificar lógica.
- Test de errores 4xx/5xx: JS centraliza el detalle HTTP y lo muestra en la región de estado sin limpiar entradas.
- Sin red externa ni credenciales.

## Decisiones justificadas

- **HTML/CSS/JS vanilla:** cumple offline y simplicidad. Alternativa: React/Vite, descartada por el alcance local y prohibición de dependencias frontend nuevas.
- **StaticFiles dentro de API:** evita servidor adicional y mantiene monolito local. Alternativa: servidor Node/SPA separado, descartada por complejidad.
- **Sin localStorage:** evita duplicar estado persistente y secretos. Alternativa: caché JS, descartada por consistencia con SQLite/API.
- **Sin cambio de servicios:** el dashboard consume contracts existentes. Alternativa: reglas JS duplicadas, descartada por deriva de scoring/unknown.
- **Evaluación sin caché persistente:** coincide con RF-05 de Spec 002. Alternativa: guardar resultado, descartada por fuera de alcance.
- **Confirmaciones de usuario:** evita acciones destructivas/guardado accidental. Alternativa: acciones automáticas, descartada por honestidad y humano en el bucle.

## Verificación RF

| RF | Parte del plan |
|---|---|
| RF-01, RF-02 | Ruta `/`, StaticFiles y activos locales |
| RF-03, RF-04 | Formulario perfil y Fetch GET/PUT |
| RF-05, RF-06, RF-07 | Preview/import en panel de ingesta |
| RF-08, RF-09, RF-10 | Listado/detalle/borrado |
| RF-11, RF-12, RF-13, RF-14 | Evaluación, desglose, unknown y incompatibilidad |
| RF-15, RF-16 | Estados de error, compatibilidad API/CLI |
