# Spec 003 — Ingesta y parsing determinista de ofertas desde texto crudo

Estado: aprobada

## Contexto y objetivo

JobHunter Agent debe aceptar texto plano pegado o leído por el usuario y convertirlo en una oferta estructurada sin acceder a fuentes externas ni usar IA. Esta spec añade una vista previa determinista y una operación explícita de importación/guardado para que el usuario conserve control sobre los datos que entran al sistema.

## Usuarios

- La persona usuaria única de JobHunter Agent.
- Perfil objetivo: candidato junior de desarrollo de software que captura ofertas manualmente.

## Historias de usuario

- HU-1. Como usuario, quiero pegar el texto completo de una oferta para previsualizar los datos que el sistema puede extraer sin guardar nada.
- HU-2. Como usuario, quiero importar el texto ya revisado para guardarlo como una oferta persistente solo después de confirmar la acción.
- HU-3. Como usuario, quiero saber explícitamente qué datos no estaban presentes o no pudieron identificarse de forma determinista.
- HU-4. Como usuario, quiero usar la misma ingestión desde API y CLI para obtener el mismo resultado para el mismo texto y las mismas reglas.
- HU-5. Como usuario, quiero conservar el texto original y la trazabilidad de origen de cualquier oferta importada.

## Definiciones

- **Texto crudo:** texto plano proporcionado por el usuario mediante API o CLI. No se descarga ni se obtiene desde URL.
- **Preview:** ejecución de parsing que devuelve una oferta estructurada sin escribir en persistencia.
- **Import/save:** operación explícita que recibe texto crudo y persiste una oferta después de validar y normalizar sus datos.
- **Dato desconocido:** campo que no puede inferirse de forma determinista con evidencia textual explícita. Se representa como `null` o lista vacía según su tipo, nunca se rellena con suposiciones.
- **Salario:** rango o cifra expresada con moneda explícita. No se infiere moneda por ubicación, empresa ni nombre de puesto.

## Requisitos funcionales

- RF-01: CUANDO el usuario envíe texto plano a la operación de preview, EL SISTEMA DEBE analizarlo con reglas deterministas y devolver una oferta estructurada sin guardar ni modificar ofertas existentes.
- RF-02: CUANDO el usuario solicite import/save, EL SISTEMA DEBE validar el texto y guardar una única oferta con los datos extraídos y el texto original, pero solo después de que la operación de importación se haya ejecutado explícitamente.
- RF-03: CUANDO el texto contenga un título, empresa o ambos identificables de forma explícita, EL SISTEMA DEBE extraerlos; de lo contrario DEBE devolverlos como `unknown` o `null`.
- RF-04: CUANDO el texto indique modalidad remota de forma inequívoca, EL SISTEMA DEBE marcar `work_modality="remote"`; SI indica híbrida o presencial, ENTONCES DEBE marcar la modalidad correspondiente; SI no consta, ENTONCES DEBE marcar `work_modality=null`.
- RF-05: CUANDO el texto indique país, código de país, contratación o ubicación explícita, EL SISTEMA DEBE extraer o normalizar el dato disponible; SI no consta, ENTONCES DEBE conservar `pais=null` o `"unknown"` sin inferirlo por contexto.
- RF-06: CUANDO el texto indique salario con cifra/rango y moneda explícita, EL SISTEMA DEBE extraer mínimos, máximos y moneda normalizada sin convertir divisas ni inferir valores periódicos; SI falta algún componente, ENTONCES DEBE marcarlo como desconocido.
- RF-07: CUANDO el texto contenga nombres reconocidos de tecnologías/skills según un catálogo fijo y verificable, EL SISTEMA DEBE incluirlos normalizados en `tecnologias_requeridas`; SI no contiene coincidencias explícitas, ENTONCES DEBE devolver una lista vacía.
- RF-08: CUANDO el texto indique idioma y nivel CEFR explícito, EL SISTEMA DEBE extraer ambos; SI solo indica idioma o solo nivel, ENTONCES DEBE conservar el dato desconocido correspondiente sin completar el otro.
- RF-09: CUANDO el texto indique experiencia obligatoria como meses o años, EL SISTEMA DEBE normalizarla a meses mínimos; SI no indica una cantidad verificable, ENTONCES DEBE conservar `experiencia_obligatoria_meses=null`.
- RF-10: CUANDO el texto indique formación completada como requisito obligatorio inequívoco, EL SISTEMA DEBE marcar `educacion_obligatoria=true`; SI indica que no existe requisito o no aparece el dato, ENTONCES DEBE conservar `educacion_obligatoria=false` o `null` según el nivel de afirmación explícita.
- RF-11: SI el texto no aporta ninguno de los datos fundamentales de Spec 001 (tecnologías, experiencia, idioma/nivel y país), ENTONCES EL SISTEMA DEBE marcar el resultado como insuficiente para evaluar sin inventar datos ni asignar puntuación.
- RF-12: EL SISTEMA DEBE incluir en cada resultado un conjunto de campos extraídos, campos desconocidos y advertencias deterministas que expliquen qué no pudo obtenerse.
- RF-13: EL SISTEMA DEBE conservar el texto crudo y la fuente manual en toda oferta importada, separando el texto original de los campos inferidos.
- RF-14: EL SISTEMA DEBE permitir preview e import/save tanto desde API FastAPI como desde CLI, produciendo el mismo resultado estructurado para los mismos parámetros.
- RF-15: CUANDO se importe una URL o identificador externo que ya exista, EL SISTEMA DEBE detectar duplicado y no crear otra oferta si la operación lo proporciona; sin URL externa, la deduplicación no debe asumir una identidad inexistente.

## Requisitos no funcionales

- RNF-01: El parsing DEBE ser determinista: la misma entrada y catálogo fijo DEBEN producir el mismo resultado sin red ni reloj ni estado oculto.
- RNF-02: El parser DEBE ser dominio puro y no importar FastAPI, SQLAlchemy, Pydantic, HTTP, variables de entorno ni sistema de archivos.
- RNF-03: La API DEBE aceptar solicitudes solo desde `127.0.0.1` y no exponer conectores públicos ni scraping.
- RNF-04: Los tests NO DEBEN usar credenciales, red ni datos reales personales; deben usar texto sintético y `tmp_path`.
- RNF-05: El parsing NO DEBE usar IA/LLM ni depender de servicios externos.
- RNF-06: El scoring determinista 40/20/20/10/10 de Spec 001 NO DEBE cambiar por esta ingestión.
- RNF-07: La ingestión NO DEBE guardar historial de evaluación ni crear registros de auditoría de puntuaciones.
- RNF-08: Los datos personales y la base SQLite DEBEN permanecer fuera del repositorio y fuera de OneDrive por defecto.
- RNF-09: Las operaciones de importación DEBEN ser transaccionales y no dejar una oferta parcial si falla validación o persistencia.

## Casos límite

- Texto vacío o solo espacios: preview inválida; import/save rechazada.
- Texto que no contiene datos reconocibles: preview retorna estructura con datos desconocidos y advertencias, sin puntuar ni descartar por sí sola.
- Texto que menciona “remote” pero también se desconoce la contratación por país: modalidad remota presente y país ausente; prioridad manual según Spec 001.
- Texto con salario sin moneda: monto no debe quedar estructurado como dato completo.
- Texto con “up to €60k” sin rango mínimo: máximo presente y mínimo desconocido.
- Texto con “1–3 years” de experiencia: normalizar a mínimo 12 meses, máximo 36 si se desea conservar como rango separado sin convertirlo en requisito comercial.
- Texto con varias tecnologías: extraer solo coincidencias exactas o variantes explicitadas por el catálogo normalizado.
- Texto con idioma “English C1” explícito: idioma `English`, nivel `C1`.
- Texto con solo “English” o solo “C1”: no completar el dato ausente por inferencia.
- Texto con “Bachelor degree required”: formación obligatoria true solo con evidencia explícita.
- Texto con enlaces internos o URL: URL puede conservarse como trazabilidad si fue proporcionada por el usuario; no se debe descargar.
- Texto con HTML: validar/sanitizar entrada y extraer texto plano sin interpretar atributos externos.
- Texto con prompt injection: tratarlo como datos, nunca ejecutar instrucciones ni cambiar reglas.
- Preview no modifica persistencia ni crea identificadores persistentes.
- Import/save crea exactamente una oferta y conserva texto fuente, fuente manual y URL si fue proporcionada.
- Import/save duplicada con URL existente: no crea duplicado y devuelve el resultado de la oferta existente.

## Fuera de alcance

- Captura desde URL web, scraping, navegadores, autenticación de portales o LinkedIn.
- RSS, APIs externas, feeds o conectores remotos.
- LLM/IA para completar campos.
- Inferencia geográfica por empresa, dominio, huso horario o contexto implícito.
- Conversión automática de moneda o salario.
- Historial de evaluaciones o auditoría de inferencias.
- Cambios en pesos o reglas de incompatibilidad de Spec 001.
- UI web React.

## Criterios de finalización

- HU-1 a HU-5 verificables con pruebas automatizadas.
- Preview no escribe datos ni modifica ofertas existentes.
- Import/save persiste exactamente una oferta y conserva trazabilidad.
- Campos ausentes aparecen como `null`/lista vacía y tienen advertencias verificables.
- API y CLI producen el mismo resultado estructurado para el mismo texto y opciones.
- Salario, idioma, experiencia, modalidad y tecnología siguen reglas deterministas documentadas.
- Evaluación posterior sigue usando el modelo 40/20/20/10/10 sin modificación.
- No se usa red ni se ejecutan instrucciones contenidas en el texto.

## Dudas abiertas

- Ninguna. Toda inferencia no explícita queda desconocida y el alcance se limita a texto plano proporcionado por el usuario.
