# Plan — Spec 003 Ingesta y parsing determinista de ofertas desde texto crudo

Estado: aprobado

## Archivos previstos

- `src/job_hunter/domain/ingestion.py` — tipos puros, resultado de parsing y normalizadores deterministas.
- `src/job_hunter/domain/parsers/` — reglas puras por campo: título/empresa, modalidad, país, salario, skills, idioma, experiencia y formación.
- `src/job_hunter/services/ingestion.py` — caso de uso preview, import/save y deduplicación usando puertos.
- `src/job_hunter/ports/ingestion.py` — contratos de repositorio/clock necesarios, si se requieren; sin SQLAlchemy ni FastAPI.
- `src/job_hunter/api/` — request/response Pydantic y endpoints `POST /offers/preview` y `POST /offers/import` o rutas equivalentes aprobadas en implementación.
- `src/job_hunter/cli/app.py` — comandos `offer ingest-preview` e `offer ingest-save`, más opciones comunes de URL/texto.
- `src/job_hunter/infrastructure/` — implementación existente de repositorios SQLAlchemy reutilizada sin duplicar persistencia.
- `tests/test_offer_ingestion_domain.py` — parsing puro y casos desconocidos.
- `tests/test_offer_ingestion_service.py` — preview sin persistencia e import/save transaccional con dobles.
- `tests/test_offer_ingestion_api.py` — endpoints locales con TestClient y SQLite temporal.
- `tests/test_offer_ingestion_cli.py` — consistencia API/CLI con directorio SQLite temporal.

## Límites de dependencia

- `domain` no importa FastAPI, Pydantic, SQLAlchemy, HTTP, variables de entorno ni archivos.
- `services` solo importa `domain` y protocolos puertos/repositorio.
- `api` y `cli` realizan validación de borde y delegan en servicios.
- `infrastructure` adapta repositorios existentes; no conoce expresiones regulares del parser.
- El reloj se inyecta en casos de uso si se registra fecha de captura; no se lee dentro del parser puro.
- El catálogo de skills se pasa como dato inmutable al parser, no se descubre por red.

## Modelo puro previsto

- `ParsedOffer`: `title`, `company`, `work_modality`, `country`, `salary_min`, `salary_max`, `salary_currency`, `technologies`, `language`, `language_level`, `experience_months`, `education_required`, `unknown_fields`, `warnings` y `text_source`.
- Los valores desconocidos usan `None` o tupla/lista vacía; no usan strings inventados.
- El texto original no se transforma en inferencias del resultado: se conserva separado en `source_text`.
- `PreviewResult`: resultado estructurado con bandera `sufficient_for_evaluation`.
- `ImportResult`: oferta persistida o oferta existente si la URL proporcionada duplica una oferta.

## Responsabilidades por capa

| Capa | Responsabilidad | RF |
|---|---|---|
| Dominio | Sanitización básica, normalización, reglas de extracción y catálogo fijo | RF-01, RF-03..RF-12 |
| Servicios | Preview sin persistencia, import/save explícito, deduplicación y trazabilidad | RF-02, RF-13, RF-15 |
| API | Entrada Pydantic, `/offers/preview`, `/offers/import`, respuestas y errores HTTP | RF-01, RF-02, RF-14 |
| CLI | Comandos de preview/save, JSON y códigos de salida consistentes con API | RF-14 |
| Infraestructura | Persistencia existente; sin lógica de parsing ni scraping | RF-02, RF-13, RF-15, RNF-09 |

## Algoritmo de parsing determinista

```text
function parse_offer_text(raw_text, skill_catalog, now):
    validar texto no vacío
    text = normalizar saltos de línea y espacios sin eliminar evidencia

    title = extraer_titulo_explicitamente(text)
    company = extraer_empresa_explicitamente(text)

    work_modality = extraer_modalidad(text)
    country = extraer_pais(text)

    salary = extraer_rango_salario(text)
    technologies = intersecar_evidencia_con_catalogo(text, skill_catalog)
    language = extraer_idioma_cefr(text)
    experience_months = extraer_experiencia_en_meses(text)
    education_required = extraer_requisito_formacion(text)

    unknown_fields = nombres de campos cuyo valor no pudo demostrarse
    warnings = advertencias deterministas por cada dato faltante o ambiguo

    sufficient = al menos uno de:
        technologies, experience_months, language, country

    return ParsedOffer(..., source_text=raw_text, unknown_fields=..., warnings=...)
```

## Reglas de extracción mínimas

- Usar regex ancladas a contexto y palabras completas; no ejecutar texto como código ni interpretar instrucciones.
- Modificadores de modalidad: coincidencia explícita con `remote/remoto`, `hybrid/híbrido`, `onsite/presencial`.
- País: solo países/códigos presentes en un catálogo o patrones explícitos conocidos; no inferir por dominio o empresa.
- Salario: separar moneda, mínimo y máximo; aceptar símbolos/códigos solo si aparecen; no convertir divisas ni inferir periodo.
- Skills: coincidencia exacta o aliases aprobados en catálogo fijo; evitar sustituciones semánticas.
- Idioma: extraer idioma y nivel CEFR solo si ambos o uno aparecen en el texto con evidencia explícita.
- Experiencia: expresiones explícitas de meses/años; convertir años solo a meses mínimos; conservar rangos como estructura separada si se implementan en una tarea posterior.
- Formación: solo `true` ante requisito inequívoco como “degree required”/“título obligatorio”; ausencia no significa false salvo negación explícita.

## Preview e import/save

- Preview:
  - Recibe texto crudo opcional URL proporcionada por usuario y catálogo fijo.
  - No consulta ni modifica repositorios.
  - Devuelve estructura, unknowns y advertencias.
- Import/save:
  - Recibe texto crudo y validación Pydantic/CLI.
  - Ejecuta preview de nuevo en el servicio para evitar diferencias.
  - Construye oferta persistible conservando fuente manual, texto original y URL si fue proporcionada.
  - Ejecuta la escritura dentro de una transacción; errores revierten.
  - Deduplica por URL si existe; sin URL no asigna identidad ni adivina duplicados por texto.

## API prevista

- `POST /offers/preview` — preview sin persistencia.
- `POST /offers/import` — importación explícita con persistencia.
- Ambos requieren entrada Pydantic y responden errores predecibles.
- Swagger debe declarar los campos de preview/import con modelos Pydantic explícitos.
- La API continúa enlazada a `127.0.0.1`.

## CLI prevista

- `offer ingest-preview --text "..." [--text-file ...] [--url ...]`.
- `offer ingest-save --text "..." [--text-file ...] [--url ...]`.
- Misma salida estructurada JSON que API para el mismo texto y parámetros.
- Preview no escribe SQLite; save usa la ruta de datos local configurada.

## Scoring y evaluación

- El parser no calcula puntuación ni modifica `evaluate_offer`.
- El resultado importado se puede evaluar con los servicios existentes sin historial.
- Las ofertas insuficientes conservan campos unknown y pueden seguir el tratamiento de Spec 001.
- La puntuación 40/20/20/10/10 no cambia ni recibe pesos de la ingestión.

## Estrategia de tests

- `pytest` sin red ni credenciales.
- Tests unitarios con texto sintético y catálogo fijo.
- Tests de desconocidos para campos presentes parcialmente o ambiguos.
- Tests de pureza: el dominio no importa FastAPI/SQLAlchemy/Pydantic/HTTP/os/path.
- Tests de preview con repositorio fake y cero escrituras.
- Tests de import/save con repositorio fake y SQLite temporal.
- Tests de transacción y duplicado por URL.
- Tests API con `TestClient` y SQLite temporal.
- Tests CLI con `tmp_path`, comparación exacta API/CLI para un set dorado pequeño.
- Cobertura objetivo: ≥90 % en parsing/dominio y ≥80 % global.

## Decisiones justificadas

- **Determinismo puro:** evita inventar datos y permite pruebas reproducibles. Alternativa: LLM, descartada por RNF-05 y honestidad estricta.
- **Sin scraping/red:** respeta el alcance actual y legalidad de fuentes. Alternativa: descargar URL, descartada por fuera de alcance.
- **Preview separado de save:** obliga a confirmar persistencia. Alternativa: persistir al parsear, descartada por RF-01/RF-02.
- **Catálogo fijo de skills:** trazabilidad y normalización repetible. Alternativa: inferencia semántica, descartada por riesgo de datos inventados.
- **Sin historial de evaluación:** mantiene RF-05 de Spec 002. Alternativa: snapshots, descartada por fuera de alcance.
- **Sin cambios al scoring:** evita doble fuente de reglas. Alternativa: ajustar pesos durante ingesta, descartada por RNF-06.
