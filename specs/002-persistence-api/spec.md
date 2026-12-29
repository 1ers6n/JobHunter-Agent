# Spec 002 — Persistencia y gestión local de perfiles y ofertas

Estado: aprobada

## Contexto y objetivo

Spec 001 permite capturar un perfil y ofertas, y evaluar compatibilidad de forma determinista. Esta spec define cómo conservar esos datos entre ejecuciones y cómo gestionarlos desde la API local y la CLI, sin perder la información ya almacenada ni cambiar las reglas de evaluación aprobadas.

## Usuarios

- La persona usuaria única de JobHunter Agent.

## Historias de usuario

- HU-1. Como usuario, quiero conservar mi perfil y mis ofertas entre ejecuciones para no volver a introducirlos.
- HU-2. Como usuario, quiero consultar y gestionar ofertas desde la API local o la CLI para mantener mi búsqueda organizada.
- HU-3. Como usuario, quiero que una evaluación use siempre mi perfil actual para recibir una recomendación vigente.
- HU-4. Como usuario de una versión anterior, quiero que mis datos existentes se conserven al actualizar para no perder mi trabajo previo.

## Definiciones

- **Datos existentes:** el perfil y las ofertas guardados por Spec 001 antes de la primera ejecución de esta versión.
- **Evaluación:** resultado derivado de aplicar las reglas deterministas de Spec 001 a una oferta y al perfil vigente. No es un registro histórico.

## Requisitos funcionales

- RF-01: CUANDO el usuario cree, consulte, edite o elimine su perfil desde la API local o la CLI, EL SISTEMA DEBE conservar el cambio, confirmar el resultado de la operación y devolver el perfil vigente en las consultas; eliminar el perfil no debe eliminar las ofertas.
- RF-02: CUANDO el usuario capture una oferta con URL y texto, o consulte, liste, edite o elimine una oferta desde la API local o la CLI, EL SISTEMA DEBE conservar el cambio y permitir consultar las ofertas vigentes.
- RF-03: CUANDO el usuario edite una oferta, EL SISTEMA DEBE conservar la fuente de origen y el enlace original de la oferta.
- RF-04: CUANDO el usuario solicite evaluar una oferta, EL SISTEMA DEBE calcular el resultado usando la oferta y el perfil vigentes, aplicar las reglas de evaluación de Spec 001 y devolver los motivos, carencias, advertencias y prioridad de revisión correspondientes.
- RF-05: EL SISTEMA DEBE devolver el resultado de cada evaluación sin guardarlo como historial; una nueva solicitud debe calcularlo de nuevo con el perfil vigente.
- RF-06: EL SISTEMA DEBE ofrecer desde API y CLI las mismas operaciones de gestión de perfiles y ofertas y los mismos resultados de evaluación para los mismos datos.
- RF-07: CUANDO se ejecute por primera vez esta versión y existan datos de una versión anterior, EL SISTEMA DEBE incorporarlos automáticamente y conservar el perfil y las ofertas existentes sin borrar ni alterar los datos de origen.
- RF-08: SI la incorporación automática de datos falla, ENTONCES EL SISTEMA DEBE conservar intactos los datos de origen y no dejar un estado parcial que pueda causar pérdida o duplicación de información.
- RF-09: CUANDO se vuelva a iniciar el sistema tras completar correctamente la incorporación, EL SISTEMA NO DEBE volver a importar los mismos datos ni crear duplicados.
- RF-10: SI no existe un perfil vigente cuando se solicita evaluar una oferta, ENTONCES EL SISTEMA DEBE informar claramente del error y no modificar la oferta.

## Requisitos no funcionales

- RNF-01: Los datos personales DEBEN almacenarse fuera del repositorio y de OneDrive.
- RNF-02: La API local DEBE aceptar conexiones únicamente desde el propio equipo; no debe exponer el servicio a la red.
- RNF-03: Las operaciones y la evaluación DEBEN ser deterministas y comprobables sin red ni credenciales reales.
- RNF-04: Una operación de escritura que falle NO DEBE dejar los datos del usuario parcialmente modificados.

## Casos límite

- No existe todavía un perfil: la API y la CLI deben informar que no hay perfil; evaluar una oferta devuelve un error claro sin cambiar la oferta.
- No existen ofertas: el listado debe devolver una colección vacía.
- Se solicita una oferta que no existe: la interfaz debe informar que no se encontró, sin modificar otros datos.
- Se borra el perfil mientras hay ofertas guardadas: las ofertas se conservan.
- Una oferta se edita: su procedencia y enlace original permanecen intactos.
- La evaluación se repite después de editar el perfil: el resultado nuevo refleja el perfil actualizado y no se conserva un historial de resultados anteriores.
- La incorporación de datos anteriores se interrumpe o encuentra datos inválidos: los datos originales permanecen intactos y el siguiente intento no debe producir duplicados.
- Se ejecutan las operaciones equivalentes desde API y CLI: el estado resultante y los resultados de evaluación deben coincidir.

## Fuera de alcance

- Conectores de ofertas, scraping o captura automática.
- Autenticación para acceso remoto o exposición pública del servicio.
- Historial de evaluaciones, métricas o auditoría de cambios.
- Cambios en las reglas de incompatibilidad, puntuación o clasificación de Spec 001.
- Interfaz web, notificaciones, scheduler o envío de candidaturas.

## Criterios de finalización

- API y CLI permiten gestionar perfiles y ofertas según RF-01 y RF-02.
- Las ediciones conservan fuente y enlace original.
- Las evaluaciones usan el perfil vigente, coinciden entre interfaces y no generan historial.
- La incorporación automática conserva los datos anteriores, es segura ante fallos y no duplica datos al repetirse.
- Las pruebas automatizadas cubren los requisitos y se ejecutan sin red ni credenciales reales.
- Se verifica que los datos se guardan fuera del repositorio y que el servicio no acepta conexiones desde otros equipos.

## Dudas abiertas

- Ninguna para redactar el borrador funcional. El diseño técnico se definirá en el plan después de la aprobación explícita de esta spec.
