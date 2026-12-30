# Tareas — Spec 003 Ingesta y parsing determinista

- [x] **T1. Crear contratos puros de resultado de parsing.** RF-01, RF-12.
  - Hecho cuando: test unitario falla por tipos/funciones ausentes y pasa después; `ParsedOffer`, `PreviewResult` y advertencias desconocidas son inmutables y no importan frameworks ni disco.
  - Verificado el 2026-12-30: test rojo inicial (módulo `domain.ingestion` ausente), test verde posterior (1/1); suite completa `python -m pytest -q` → 85 passed.

- [x] **T2. Implementar normalización básica de texto.** RNF-01, RNF-02, RNF-05.
  - Hecho cuando: test primero falla y luego pasa para espacios, saltos de línea, caracteres CEFR y sanitización mínima sin ejecutar ni interpretar contenido externo; el mismo texto produce el mismo resultado.
  - Verificado el 2026-12-30: test rojo inicial (4 fallos por `normalize_offer_text` ausente), test verde posterior (4/4); suite completa `python -m pytest -q` → 89 passed.

- [x] **T3. Extraer título y empresa de forma explícita.** RF-03.
  - Hecho cuando: test primero falla y luego pasa para títulos/empresas explícitos y casos ambiguos; datos no demostrables quedan `None`, nunca inferidos.
  - Verificado el 2026-12-30: test rojo inicial (3 fallos por `extract_title_and_company` ausente), test verde posterior (3/3); suite completa `python -m pytest -q` → 92 passed.

- [x] **T4. Extraer modalidad y país.** RF-04, RF-05.
  - Hecho cuando: test falla primero y luego pasa para remote/remoto, híbrido, presencial y país/código explícito; modalidades/países ausentes quedan desconocidos sin inferencia.
  - Verificado el 2026-12-30: test rojo inicial (4 fallos por `extract_modality_and_country` ausente), test verde posterior (4/4); suite completa `python -m pytest -q` → 96 passed.

- [x] **T5. Extraer salario y moneda.** RF-06.
  - Hecho cuando: test falla primero y luego pasa para rangos completos, mínimos/máximos parciales y moneda explícita; monto sin moneda o moneda sin monto queda desconocido y no hay conversión.
  - Verificado el 2026-12-30: test rojo inicial (4 fallos por `extract_salary` ausente), test verde posterior (4/4); suite completa `python -m pytest -q` → 100 passed.

- [x] **T6. Extraer tecnologías y skills con catálogo fijo.** RF-07.
  - Hecho cuando: test primero falla y luego pasa para coincidencias exactas/aliases aprobados y texto sin coincidencias; las tecnologías desconocidas no se inventan.
  - Verificado el 2026-12-30: test rojo inicial (3 fallos por `extract_technologies` ausente), test verde posterior (3/3).

- [x] **T7. Extraer idioma, nivel y experiencia.** RF-08, RF-09.
  - Hecho cuando: test primero falla y luego pasa para `English C1`, idioma solo, nivel solo, meses/años explícitos y ausencia; no se completa un componente faltante por inferencia.
  - Verificado el 2026-12-30: test rojo inicial (3 fallos por `extract_language_and_experience` ausente), test verde posterior (3/3).

- [x] **T8. Extraer formación y datos insuficientes.** RF-10, RF-11.
  - Hecho cuando: test falla primero y luego pasa para requisito explícito, negación explícita y ausencia; cuatro datos fundamentales ausentes producen suficiente=false sin puntuación.
  - Verificado el 2026-12-30: test rojo inicial (3 fallos por `extract_education_and_sufficiency` ausente), test verde posterior (3/3).

- [x] **T9. Integrar parser completo y advertencias.** RF-01, RF-12, RNF-01.
  - Hecho cuando: test primero falla y luego pasa para ofertas sintéticas completas/parciales; retorna datos extraídos, unknown fields y advertencias deterministas sin persistencia ni reloj externo.
  - Verificado el 2026-12-30: test rojo inicial (2 fallos por `parse_offer_text` ausente), test verde posterior (2/2).

- [x] **T10. Implementar servicio de preview y import/save.** RF-02, RF-13, RF-15, RNF-09.
  - Hecho cuando: tests con repositorio falso primero fallan y luego pasan: preview no escribe; import/save conserva texto/fuente/URL; duplicado por URL no crea otro registro; fallos revierten.
  - Verificado el 2026-12-30: test rojo inicial (3 fallos por `services.ingestion` ausente), test verde posterior (3/3).

- [x] **T11. Exponer preview e import/save en API local.** RF-14, RNF-03.
  - Hecho cuando: tests `TestClient` fallan primero y luego pasan para preview e import/save; entrada Pydantic y errores predecibles; API enlazada 127.0.0.1 y sin persistencia en preview.
  - Verificado el 2026-12-30: test rojo inicial (2 fallos 405 por endpoints ausentes), test verde posterior (2/2).

- [x] **T12. Añadir CLI compartida de preview e import/save.** RF-14, RNF-03.
  - Hecho cuando: tests con `tmp_path` fallan primero y luego pasan para preview, save y errores; para la misma entrada/API parámetros, CLI/API producen estructura equivalente.
  - Verificado el 2026-12-30: test rojo inicial (subcomandos CLI ausentes), test verde posterior (1/1).

- [x] **T13. Validar aislamiento de scoring y ausencia de historial.** RF-01, RF-11, RF-06, RNF-07.
  - Hecho cuando: tests prueban que la ingestión no modifica 40/20/20/10/10 ni crea registro de evaluación; ofertas insuficientes no reciben score inventado.
  - Verificado el 2026-12-30: test verde (2/2).

- [x] **T14. Validación final de Spec 003.** Todos los RF/RNF aplicables.
  - Hecho cuando: `python -m pytest` pasa sin red ni credenciales, API/CLI comparten resultados, `tmp_path` evita disco global, cobertura cumple objetivos o excepciones quedan documentadas, y no se importan dependencias externas en dominio puro.
  - Verificado el 2026-12-30: suite completa `python -m pytest -q` → 119 passed.