# Spec 004 — Dashboard web local para perfil y ofertas

Estado: implementada

## Contexto y objetivo

JobHunter Agent debe ofrecer una interfaz web local ligera, servida por FastAPI en `127.0.0.1`, para gestionar el perfil, revisar oportunidades, ingerir texto plano y evaluar ofertas sin cambiar la lógica determinista aprobada.

El dashboard es una interfaz sobre los endpoints y servicios existentes. No reemplaza la CLI ni introduce reglas nuevas de dominio, persistencia o evaluación.

## Usuarios

- La persona usuaria única de JobHunter Agent.
- Usuario que quiere trabajar desde el navegador local sin servicios externos ni CDN.

## Historias de usuario

- HU-1. Como usuario, quiero abrir `GET /` en el navegador local para acceder a un dashboard que conserve `/docs` y `/redoc`.
- HU-2. Como usuario, quiero consultar y actualizar mi perfil desde la interfaz local.
- HU-3. Como usuario, quiero pegar texto plano de una oferta y ver una vista previa estructurada antes de guardar.
- HU-4. Como usuario, quiero confirmar explícitamente la importación para crear una oferta solo después de revisar los datos.
- HU-5. Como usuario, quiero listar, consultar y borrar ofertas desde el dashboard.
- HU-6. Como usuario, quiero evaluar una oferta en tiempo real y ver su desglose 40/20/20/10/10, incompatibilidades y advertencias sin historial.

## Definiciones

- **Dashboard:** página local HTML servida por FastAPI, con CSS y JavaScript vanilla.
- **Vista previa:** presentación de `POST /offers/preview` sin persistencia.
- **Confirmación de guardado:** acción posterior que exige intervención explícita del usuario antes de llamar al endpoint de importación.
- **Evaluación:** resultado vigente calculado por `POST /offers/{offer_id}/evaluate`; no crea registros históricos.
- **Desconocido:** campo sin evidencia determinista que se muestra como `unknown`, vacío o `null` según el contrato de la API.

## Requisitos funcionales

- RF-01: CUANDO el usuario abra `GET /`, EL SISTEMA DEBE servir una interfaz HTML local y mantener disponibles `/docs` y `/redoc`.
- RF-02: EL SISTEMA DEBE servir CSS y JavaScript vanilla desde el propio paquete/API, sin dependencias externas ni CDN.
- RF-03: CUANDO el usuario consulte el perfil, EL SISTEMA DEBE llamar a `GET /profile` y mostrar sus campos editables.
- RF-04: CUANDO el usuario guarde el perfil, EL SISTEMA DEBE enviar los cambios a `PUT /profile` y mostrar confirmación o error sin ocultar la respuesta.
- RF-05: CUANDO el usuario pegue texto plano de una oferta, EL SISTEMA DEBE solicitar una vista previa mediante `POST /offers/preview` y mostrar campos extraídos, `unknown` y advertencias.
- RF-06: EL SISTEMA NO DEBE guardar una oferta al mostrar una vista previa.
- RF-07: CUANDO el usuario confirme la importación desde una vista previa, EL SISTEMA DEBE ejecutar el endpoint de importación existente y persistir una sola oferta.
- RF-08: CUANDO el usuario consulte ofertas, EL SISTEMA DEBE listar las ofertas disponibles mediante el endpoint existente y permitir abrir el detalle de una seleccionada.
- RF-09: CUANDO el usuario solicite el detalle de una oferta, EL SISTEMA DEBE mostrar los datos persistidos y separar el texto original de los campos inferidos.
- RF-10: CUANDO el usuario confirme borrar una oferta, EL SISTEMA DEBE llamar al endpoint existente de borrado y actualizar el listado sin borrar otras ofertas.
- RF-11: CUANDO el usuario solicite evaluar una oferta, EL SISTEMA DEBE llamar a `POST /offers/{offer_id}/evaluate` y mostrar el resultado vigente sin persistir el resultado.
- RF-12: EL SISTEMA DEBE mostrar el desglose 40/20/20/10/10 con puntos obtenidos sobre máximos, motivos, carencias y warnings.
- RF-13: SI faltan datos fundamentales, ENTONCES EL DASHBOARD DEBE mostrarlos explícitamente como `unknown` o vacío y conservar la prioridad/advertencia devuelta por el backend.
- RF-14: SI la evaluación marca incompatibilidad excluyente o información insuficiente, EL SISTEMA DEBE mostrar el motivo visible y `score=null` o descarte sin ocultarlo detrás de una puntuación.
- RF-15: EL SISTEMA DEBE mostrar mensajes claros en la interfaz ante respuestas HTTP 4xx/5xx (incluidos 422 de validación, 400 sin perfil, 404 y 5xx), además de estados de carga/vacío, sin perder el dato introducido por el usuario.
- RF-16: EL SISTEMA DEBE mantener compatibles los endpoints JSON existentes y no requerir cambios en la CLI.

## Requisitos no funcionales

- RNF-01: La interfaz DEBE ejecutarse solo desde `127.0.0.1` y no exponer una URL pública.
- RNF-02: HTML, CSS y JavaScript DEBEN ejecutarse sin CDN, frameworks externos ni activos remotos.
- RNF-03: El dashboard DEBE ser usable con 375 px de ancho y mantener foco visible, etiquetas descriptivas y navegación por teclado.
- RNF-04: No se DEBE ejecutar JavaScript remoto ni almacenar datos personales fuera de la persistencia/local-first existente.
- RNF-05: El dashboard NO DEBE cambiar el dominio, servicios, scoring, esquemas SQLite ni el historial de evaluación.
- RNF-06: Los tests DEBEN usar `pytest`, `TestClient`, SQLite temporal y sin red externa.
- RNF-07: Las acciones destructivas DEBEN requerir confirmación visible del usuario.
- RNF-08: Los estados y acciones DEBEN ser consistentes con los contratos JSON existentes.
- RNF-09: El dashboard DEBE mantener `/docs` y `/redoc` operativos y accesibles.

## Casos límite

- Perfil sin guardar: el formulario muestra valores vacíos/unknown y permite crear o actualizar sin datos inventados.
- Oferta sin perfil: evaluación muestra error claro sin modificar perfil/oferta.
- Texto vacío: preview rechazada y el usuario conserva el texto y recibe error.
- Preview con datos ausentes: muestra unknown/advertencias y no ofrece guardar hasta confirmación explícita.
- Importación confirmada con URL duplicada: mantiene una sola oferta y muestra el existente.
- Oferta inexistente: detalle/evaluación/borrado muestran error sin alterar el listado.
- Evaluación insuficiente: muestra score null y motivo exacto.
- Evaluación descartada por incompatibilidad: muestra incompatibilidad y no muestra puntuación inflada.
- Sin ofertas: listado vacío con instrucción clara para importar.
- Error de red local/API: muestra mensaje de error y conserva perfil/texto/formulario introducido.
- Oferta remota sin país: destaca prioridad de revisión y ubicación 5/10 si corresponde.

## Fuera de alcance

- React, Vue, componentes externos o frameworks JS.
- CDN, fuentes remotas, imágenes remotas o analytics.
- Autenticación pública remota.
- Cambios de dominio, scoring o persistencia.
- Historial de evaluaciones.
- Captura desde URL/scraping.
- Nuevos estados de oferta fuera de los estados definidos por Spec 001/002.

## Criterios de finalización

- `GET /` entrega el dashboard completo con HTML/CSS/JS locales.
- `/docs` y `/redoc` siguen accesibles.
- Perfil, preview/import, listado/detalle/borrado y evaluación funcionan desde navegador local.
- Confirmación visible antes de guardar o borrar.
- Errores 4xx/5xx visibles con mensaje claro y sin perder datos introducidos.
- Campos unknown y warnings visibles.
- Desglose de evaluación visible con 40/20/20/10/10.
- Pruebas sin red ni credenciales y SQLite temporal.
- Compatibilidad total con API/CLI existentes.

## Dudas abiertas

- Ninguna para el alcance funcional: el dashboard consume los contratos existentes y no introduce lógica de negocio en el frontend.
