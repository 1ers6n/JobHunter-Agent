# Spec 001 — Perfil profesional y evaluación determinista de ofertas capturadas manualmente

Estado: implementada

## Contexto y objetivo

JobHunter Agent permite a perfiles junior de desarrollo de software buscar, evaluar y organizar oportunidades de empleo remoto.

Esta primera spec define:
- El perfil profesional del usuario.
- La captura manual de ofertas (URL + texto completo).
- La evaluación determinista de compatibilidad con incompatibilidades excluyentes y puntuación explicable.
- La edición/borrado del perfil y la re-evaluación de ofertas guardadas.

## Usuarios

- Candidato junior (estudiante de último año de Ingeniería Electrónica, sin experiencia comercial, con conocimientos básicos en Python, Django, React, HTML/CSS/JS, Git/GitHub).

## Historias de usuario

- HU-1. Como usuario junior, quiero crear mi perfil profesional para que el sistema evalúe mi compatibilidad con ofertas.
- HU-2. Como usuario, quiero capturar manualmente una oferta (URL + texto) para que el sistema la evalúe.
- HU-3. Como usuario, quiero que el sistema detecte incompatibilidades excluyentes (idioma, ubicación/contratación desde España o Colombia, experiencia obligatoria) y marque la oferta como descartada con la razón visible.
- HU-4. Como usuario, quiero que el sistema calcule una puntuación de compatibilidad (0-100) cuando no hay incompatibilidades excluyentes ni datos insuficientes, indicando motivos y carencias y penalizando los datos unknown.
- HU-5. Como usuario, quiero editar o borrar mi perfil en cualquier momento y re-evaluar ofertas guardadas.
- HU-6. Como usuario, quiero que las ofertas con datos insuficientes o campos unknown se descarten, penalicen y adviertan de posible baja calidad o falsedad, para no confiar en puntuaciones infladas.

## Definiciones

| Campo | Tipo | Descripción |
|---|---|---|
| `country_of_residence` | string ISO 3166-1 alpha-2 | País de residencia actual. Ej.: `"ES"` o `"CO"`. |
| `eligible_hiring_countries` | list[string] | Países desde los que puede ser contratado. Inicialmente incluye `["ES", "CO"]`. |
| `work_modalities` | list[string] | Modalidades de trabajo. Ej.: `["remote"]`. |
| `target_roles` | list[string] | Roles objetivo. |
| `target_seniority` | list[string] | Seniority objetivo. Ej.: `["internship", "trainee", "junior"]`. |
| `target_schedules` | list[string] | Jornadas objetivo. Ej.: `["full_time", "part_time"]`. |
| `education` | list[record] | `degree`, `institution`, `status` (`in_progress`/`completed`), `notes` opcional. |
| `skills` | list[record] | `name`, `level` (`learning`/`basic`/`intermediate`/`advanced`), `category` opcional. |
| `languages` | list[record] | `language`, `level` (`A1`/`A2`/`B1`/`B2`/`C1`/`C2`/`native`). |
| `commercial_experience_months` | integer >= 0 | Experiencia comercial en meses. Inicialmente `0`. |
| `projects` | list[record] | `name`, `description`, `technologies`, `type` (`personal`/`academic`), `url` opcional. |
| `updated_at` | datetime | Última modificación del perfil. |

### Campos normalizados de la oferta evaluada

- `idioma_requerido` (string o `None`) y `nivel_idioma_requerido` (nivel CEFR, ej. `"B1"`, o `None`).
- `pais` (código ISO o `None`; `"Worldwide"` y valores no especificados se normalizan a `None`/`unknown`).
- `work_modality` (string o `None`; ej. `"remote"`, `"hybrid"`, `"onsite"`; ausente o `"unknown"` se normaliza a `None`/`"unknown"`). Una oferta es remota cuando el valor normalizado a minúsculas es `"remote"`.
- `experiencia_obligatoria_meses` (entero >= 0 o `None`).
- `tecnologias_requeridas` (lista de strings).
- `educacion_obligatoria` (booleano o `None`; `None` indica que el requisito no se ha capturado, `true` que exige formación completada y `false` que se confirmó que no la exige).

### Datos ausentes y datos suficientes

Se considera dato fundamental ausente/unknown:

- Tecnologías: `tecnologias_requeridas` ausente o lista vacía.
- Experiencia: `experiencia_obligatoria_meses` ausente o `None` (`0` cuenta como dato presente).
- Idioma: `idioma_requerido` ausente/unknown o `nivel_idioma_requerido` ausente o no CEFR.
- País: `pais` ausente, `None`, `"unknown"`, `"Worldwide"` o vacío.

Una oferta tiene datos suficientes si al menos uno de los cuatro datos fundamentales está presente.

## Decisiones operativas

1. **Extracción desde texto libre (MVP):** solo reglas deterministas simples (regex/palabras clave) para detectar idioma y nivel CEFR, años de experiencia, país y tecnologías conocidas. Todo lo que no sea explícito se deja como `"unknown"`/`None`.
2. **Puntuación unificada (0-100):** modelo aditivo 40/20/20/10/10:
   - 40 puntos: tecnologías y nivel (10 puntos por cada tecnología requerida no cubierta por el perfil, máximo 40).
   - 20 puntos: experiencia (se resta `min(20, max(0, experiencia_requerida_meses - experiencia_comercial_meses))`).
   - 20 puntos: idiomas (se resta 20 si el nivel requerido supera el nivel del perfil para ese idioma).
   - 10 puntos: ubicación/modalidad (se resta 10 si el país de la oferta no está en `eligible_hiring_countries`).
   - 10 puntos: formación (se resta 10 si la oferta exige formación completada y el perfil no tiene ningún título `completed`).
   - La puntuación final es `max(0, 100 - deducciones)`.
   - El desglose muestra un motivo por bloque con los puntos obtenidos sobre el máximo (tecnologías /40, experiencia /20, idiomas /20, ubicación/modalidad /10, formación /10) y una lista explícita de carencias concretas.
   - Si existe una incompatibilidad excluyente, la oferta se clasifica como **no recomendable/descartada** independientemente de la puntuación.
3. **Datos faltantes o ambiguos:** nunca inventar ni asumir. Los datos unknown se penalizan en la puntuación y generan advertencias; no se otorgan puntos completos por datos ausentes. Si faltan los cuatro datos fundamentales, la oferta se descarta por información insuficiente; si falta país en una oferta remota, no se descarta y se marca como prioritaria para revisión manual; si falta país y no es remota, se penaliza el bloque de ubicación/modalidad. La modalidad solo se usa para decidir el tratamiento del país ausente: si el país está presente, no resta puntos.
4. **Penalización por datos unknown (oferta no descartada):**

   | Bloque | Máximo | Dato ausente/unknown | Puntos obtenidos |
   |---|---:|---|---:|
   | Tecnologías | 40 | sin tecnologías | 20 |
   | Experiencia | 20 | sin experiencia | 10 |
   | Idiomas | 20 | sin idioma o nivel | 10 |
   | Ubicación/modalidad | 10 | sin país y remota | 5 (prioridad de revisión manual) |
   | Ubicación/modalidad | 10 | sin país y no remota | 0 |
   | Formación | 10 | `None` cuando el requisito no se ha capturado | se mantiene la regla actual del bloque de formación |

   El resto del modelo 40/20/20/10/10 se mantiene. Si faltan dos o más de los cuatro datos fundamentales, se añade una advertencia de posible oferta de baja calidad o falsa.

## Requisitos funcionales

- RF-01: El sistema DEBE permitir crear, editar y borrar el perfil con los campos definidos.
- RF-02: El sistema DEBE aceptar la captura manual de una oferta (URL + texto completo) y almacenarla con fuente `"manual"`, URL original, fecha de captura y texto.
- RF-03: SI la oferta presenta una incompatibilidad excluyente (idioma, ubicación/contratación desde España o Colombia, experiencia obligatoria), ENTONCES EL SISTEMA DEBE marcarla como descartada sin puntuación y mostrar la razón.
- RF-04: CUANDO no existen incompatibilidades excluyentes ni datos insuficientes, EL SISTEMA DEBE calcular una puntuación 0-100 con el modelo 40/20/20/10/10 penalizando los datos unknown (decisión operativa 4) y mostrar motivos y carencias desglosados por bloque (tecnologías, experiencia, idiomas, ubicación/modalidad y formación), indicando puntos obtenidos sobre el máximo de cada bloque y una lista explícita de carencias.
- RF-05: El sistema DEBE permitir re-evaluar ofertas guardadas al modificar el perfil.
- RF-06: La lógica de evaluación DEBE estar desacoplada de la base de datos y de la captura de ofertas.
- RF-07: SI la oferta no aporta ninguno de los cuatro datos fundamentales (tecnologías, experiencia, idioma y país), ENTONCES EL SISTEMA DEBE clasificarla como `"descartada"`, con `score: null` y motivo `"Información insuficiente para evaluar"`.
- RF-08: CUANDO una oferta no indica país pero es remota (`work_modality == "remote"`), EL SISTEMA DEBE no descartarla por la falta de país, marcarla como prioritaria para revisión manual de elegibilidad de contratación (`manual_review_priority: true`) y otorgar 5/10 puntos en ubicación/modalidad; otras incompatibilidades excluyentes siguen descartando la oferta.
- RF-09: SI una oferta no indica país y no es remota, ENTONCES EL SISTEMA DEBE otorgar 0/10 puntos en ubicación/modalidad y añadir una advertencia, sin descartarla por la falta de país.
- RF-10: CUANDO falten tecnologías, experiencia o idioma/nivel en una oferta no descartada, EL SISTEMA DEBE penalizar el bloque correspondiente sin otorgar puntos completos (tecnologías 20/40, experiencia 10/20, idioma 10/20).
- RF-11: SI faltan dos o más de los cuatro datos fundamentales (tecnologías, experiencia, idioma/nivel y país), ENTONCES EL SISTEMA DEBE añadir una advertencia de posible oferta de baja calidad o falsa, indicando los datos ausentes.

## Requisitos no funcionales

- RNF-01: Los tests DEBEN ejecutarse con `pytest` sin red ni credenciales reales.
- RNF-02: La evaluación DEBE ser determinista y verificable.
- RNF-03: La interfaz de evaluación DEBE ser accesible mediante API y/o CLI mínima.

## Casos límite

- Oferta con idioma requerido explícito que el perfil no alcanza -> incompatibilidad excluyente, descartada.
- Oferta con país explícito fuera de `eligible_hiring_countries` -> incompatibilidad excluyente, descartada.
- Oferta con experiencia obligatoria explícita mayor que la experiencia comercial del perfil -> incompatibilidad excluyente, descartada.
- Oferta sin tecnologías, experiencia, idioma ni país -> descartada, `score: null`, motivo `"Información insuficiente para evaluar"`; prevalece aunque `work_modality == "remote"`.
- Oferta remota sin país pero con al menos un dato fundamental presente -> no descartada por país, `manual_review_priority: true`, ubicación/modalidad 5/10 y advertencia de revisión manual prioritaria.
- Oferta sin país y no remota (incluida modalidad unknown) -> no descartada por país, ubicación/modalidad 0/10 y advertencia.
- Oferta remota sin país con otra incompatibilidad excluyente (idioma, experiencia) -> descartada por esa incompatibilidad; la falta de país no la salva.
- Oferta con país `"Worldwide"` o `"unknown"` -> tratada como país ausente (RF-08/RF-09).
- Oferta sin nivel de idioma indicado -> dato unknown, idiomas 10/20 y advertencia; no descarte automático.
- Oferta sin tecnologías requeridas, pero con experiencia/idioma/país -> no es insuficiente; tecnologías 20/40.
- Oferta sin experiencia indicada (`None`), pero con otros datos -> experiencia 10/20 y advertencia; `0` meses cuenta como dato presente.
- Oferta con dos o más datos fundamentales ausentes (sin llegar a los cuatro) -> advertencia de posible oferta de baja calidad o falsa.
- Oferta con tecnologías no dominadas -> se calcula puntuación, no se descarta.
- URL duplicada exacta -> devolver la oferta existente con aviso.

## Fuera de alcance

- Fuentes externas (API/RSS/scraping), automatización de LinkedIn.
- IA/LLM en la evaluación.
- Interfaz web React y frontend.
- Gestión de CV, cartas de presentación, envío de candidaturas.
- Exportación total/borrado total de datos (spec posterior).
- Verificación externa de autenticidad de ofertas o detección antifraude; la advertencia de baja calidad/falsa es una señal determinista por datos ausentes.
- Pesos configurables del modelo de puntuación.

## Criterios de finalización

- HU-1 a HU-5 implementadas y verificables.
- Criterios de puntuación documentados y claros.
- Cobertura de tests >= 90 % en lógica de evaluación y >= 80 % global.
- Crear, editar, borrar perfil y re-evaluar ofertas funciona sin errores.

## Validación (T7/T11, 2026-12-29)

Ejecución final: `python -m pytest specs/001-perfil-evaluacion-manual/tests/ -q` → 42 tests en verde. `uv` no está instalado.
Verificación de CLI como subproceso real con `PYTHONUTF8=1` y `PYTHONIOENCODING=utf-8`: oferta remota compatible con prioridad manual y score 95; oferta sin los cuatro datos fundamentales descartada con `score: null` y motivo exacto en UTF-8.

| RF | Tests automatizados | Verificación adicional | Estado |
|---|---|---|---|
| RF-01 | `test_profile_set_creates_and_updates`, `test_profile_delete`, `test_profile_set_rejects_invalid_json` | CLI procesa alta, edición y borrado | Cubierto |
| RF-02 | `test_offer_add_manual_and_duplicate`, `test_offer_add_rejects_invalid_url_or_empty_text`, `test_offer_add_requires_text_or_text_file` | CLI guarda la oferta manual y evita duplicados | Cubierto |
| RF-03 | `test_incompatibilidad_idioma`, `test_incompatibilidad_pais`, `test_incompatibilidad_experiencia`, `test_pais_unknown_no_es_incompatibilidad`, `test_idioma_sin_nivel_no_es_incompatibilidad` | Incompatibilidades puras producen causa de descarte | Cubierto |
| RF-04 | `test_score_perfil_completo`, `test_score_tecnologia_faltante`, `test_score_experiencia`, `test_score_idioma`, `test_score_educacion_obligatoria`, `test_score_no_baja_de_cero`, `test_desglose_puntuacion_completa`, `test_desglose_carenzas_y_puntos_por_bloque` | Desglose de cinco bloques y carencias | Cubierto |
| RF-05 | `test_profile_set_creates_and_updates` | La CLI vuelve a cargar el perfil al evaluar cada oferta | Cubierto |
| RF-06 | `test_evaluator.py` invoca funciones puras con diccionarios | `evaluator.py` solo depende de `typing` | Cubierto |
| RF-07 | `test_oferta_sin_datos_fundamentales`, `test_oferta_sin_datos_fundamentales_remota`, `test_oferta_sin_datos_fundamentales_descartada_cli` | Subproceso real verifica `score: null` y motivo exacto en UTF-8 | Cubierto |
| RF-08 | `test_desglose_remota_sin_pais_5_puntos`, `test_offer_evaluate_remote_sin_pais_manual_review` | Subproceso real: remota compatible, score 95 y prioridad manual | Cubierto |
| RF-09 | `test_desglose_sin_pais_no_remota_0_puntos`, `test_offer_evaluate_sin_pais_no_remota_penalizacion` | Verifica bloque de ubicación 0/10 y sin prioridad manual | Cubierto |
| RF-10 | `test_desglose_unknown_tecnologias_20_40`, `test_desglose_unknown_experiencia_10_20`, `test_desglose_unknown_idioma_10_20` | Verifica penalizaciones por cada bloque | Cubierto |
| RF-11 | `test_desglose_advertencia_multiples_ausentes`, `test_oferta_con_dos_datos_ausentes_advertencia_cli` | Verifica advertencia de baja calidad una sola vez | Cubierto |

Observaciones de validación:

- La captura usa flags explícitas de CLI (`--idioma`, `--nivel-idioma`, `--pais`, `--experiencia-meses`, `--tecnologia`); no hay extracción automática por regex desde `text` (decisión operativa 1 no implementada en esta iteración).
- Las deducciones por ubicación, experiencia e idioma no son alcanzables desde `offer evaluate` en el flujo normal porque esos casos ya son incompatibilidad excluyente (`descartada`); `desglosar_puntuacion` las calcula si se invoca directamente. En la CLI, `reasons` y `gaps` van vacíos para ofertas descartadas (el motivo está en `incompatibility`).
- La cobertura numérica (≥90 % dominio / ≥80 % global) no se midió.
- Con `PYTHONUTF8=1`/`PYTHONIOENCODING=utf-8` (o TTY nativa de Windows) los acentos se muestran correctos; al capturar stdout en PowerShell sin UTF-8 la consola puede verse mal, aunque los archivos JSON se guardan en UTF-8.

## Notas

- Aprobada el 2026-12-29 con posibilidad de mejoras en futuras iteraciones; implementada y validada el 2026-12-29.
- Decisiones operativas 1-4 acordadas el 2026-12-29.
- Tareas T1-T11 completadas.
- `offer add` persiste como `None` los campos opcionales no capturados; tecnologías quedan como lista vacía (unknown). `--educacion-obligatoria` solo guarda `true` cuando se especifica.
- Cierre T10-T11: RF-07 a RF-11 implementadas; 42 tests pasan con `python -m pytest specs/001-perfil-evaluacion-manual/tests/ -q`.
