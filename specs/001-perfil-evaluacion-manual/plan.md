# Plan — Spec 001 Perfil profesional y evaluación determinista de ofertas capturadas manualmente

## Archivos creados o modificados

- `specs/001-perfil-evaluacion-manual/spec.md` — spec aprobada con el perfil y criterios de evaluación (incluye RF-07 a RF-11 y penalizaciones por datos unknown).
- `specs/001-perfil-evaluacion-manual/plan.md` — este documento.
- `specs/001-perfil-evaluacion-manual/tasks.md` — tareas pequeñas T1–T11.
- `specs/001-perfil-evaluacion-manual/evaluator.py` — lógica determinista pura (sin FastAPI, sin SQLite, sin red).
- `specs/001-perfil-evaluacion-manual/tests/test_evaluator.py` — tests `pytest` con fixtures simuladas.
- `specs/001-perfil-evaluacion-manual/cli.py` — CLI mínima; `offer add` captura `--modalidad`; `offer evaluate` añade `reasons`, `gaps`, `manual_review_priority` y `warnings`.

## Responsabilidades

| Módulo / Archivo | Responsabilidad |
|---|---|
| `evaluator.py` | Funciones puras: `detectar_incompatibilidad_excluyente(oferta, perfil)` (incluye información insuficiente), `calcular_puntuacion(oferta, perfil)`, `desglosar_puntuacion(oferta, perfil)` (penaliza unknown) y `evaluar_oferta(oferta, perfil)` (resultado final: recomendación, motivo, score, reasons, gaps, `manual_review_priority` y warnings). Reciben diccionarios Python; sin dependencias externas ni red. |
| `tests/test_evaluator.py` | Tests unitarios con casos de incompatibilidad, información insuficiente, país ausente/remota, penalización de unknown, advertencia de baja calidad/falsa y desglose. |
| `cli.py` (T5, T10) | Interfaz mínima; `offer add --modalidad` guarda `work_modality`; `offer evaluate` imprime el resultado de `evaluar_oferta` (incluye `manual_review_priority` y `warnings`; `reasons`/`gaps` vacíos y `score: null` si la oferta está descartada). |

## Algoritmo en pseudocódigo

```
FUNCTION datos_ausentes(oferta):
    ausentes = []
    SI oferta.tecnologias_requeridas es ausente/vacía: ausentes += ["tecnologías"]
    SI oferta.experiencia_obligatoria_meses es None: ausentes += ["experiencia"]
    SI oferta.idioma_requerido no es conocido O nivel no es CEFR: ausentes += ["idioma"]
    SI oferta.pais es ausente/unknown/Worldwide: ausentes += ["país"]
    RETORNAR ausentes

FUNCTION es_remota(oferta):
    RETORNAR clean(oferta.work_modality).lower() == "remote"

FUNCTION detectar_incompatibilidad_excluyente(oferta, perfil):
    SI len(datos_ausentes(oferta)) == 4:
        RETORNAR "Información insuficiente para evaluar"
    # Idioma: solo si la oferta especifica idioma y nivel
    SI oferta.idioma_requerido != None Y oferta.nivel_idioma_requerido != None:
        SI perfil no tiene ese idioma con nivel >= nivel_requerido:
            RETORNAR "idioma"
    # Ubicación: solo si la oferta especifica un país conocido
    SI oferta.pais != None Y oferta.pais != "unknown" Y oferta.pais != "Worldwide":
        SI oferta.pais NOT IN perfil.eligible_hiring_countries:
            RETORNAR "ubicación"
    # Experiencia obligatoria
    SI oferta.experiencia_obligatoria_meses != None:
        SI oferta.experiencia_obligatoria_meses > perfil.commercial_experience_months:
            RETORNAR "experiencia"
    RETORNAR None

FUNCTION desglosar_puntuacion(oferta, perfil):
    score = 100; reasons = []; gaps = []
    # Tecnologías: vacía/ausente -> 20/40; si no, 40 - min(40, 10 * faltantes)
    faltantes = [t para t en oferta.tecnologias_requeridas
                 si no existe skill con name == t en perfil.skills]
    bloque = 40 - min(40, 10 * len(faltantes)) SI oferta.tecnologias_requeridas no es ausente/vacía
    SI oferta.tecnologias_requeridas es ausente/vacía: bloque = 20
    score -= 40 - bloque
    reasons.append("Tecnologías {bloque}/40: ...")
    gaps.extend(["Falta tecnología: <t>." para t en faltantes])
    # Experiencia: None -> 10/20; si no, 20 - min(20, max(0, requerida - perfil))
    diff = max(0, (oferta.experiencia_obligatoria_meses or 0) - (perfil.commercial_experience_months or 0))
    bloque = 20 - min(20, diff) SI oferta.experiencia_obligatoria_meses != None
    SI oferta.experiencia_obligatoria_meses es None: bloque = 10
    score -= 20 - bloque
    reasons.append("Experiencia {bloque}/20: ...")
    SI diff > 0: gaps.append("Faltan {diff} meses de experiencia comercial ...")
    # Idiomas: requisito no explícito -> 10/20; si no, 0/20 si no cubierto, 20/20 si cubierto
    bloque = 20; SI requisito explícito no cubierto: bloque = 0
    SI idioma/nivel no explícito: bloque = 10
    score -= 20 - bloque
    reasons.append("Idiomas {bloque}/20: ...")
    SI requisito explícito no cubierto: gaps.append("Idioma: se requiere ...")
    # Ubicación/modalidad:
    #   país ausente + remota -> 5/10
    #   país ausente + no remota -> 0/10
    #   país conocido elegible -> 10/10
    #   país conocido no elegible -> 0/10
    bloque = 10
    SI oferta.pais es ausente/unknown/Worldwide: bloque = 5 SI es_remota(oferta) SI NO: bloque = 0
    SI oferta.pais conocido no elegible: bloque = 0
    score -= 10 - bloque
    reasons.append("Ubicación {bloque}/10: ...")
    SI oferta.pais es ausente/unknown/Worldwide: SI es_remota(oferta): gaps.append("País no especificado en oferta remota; revisión manual prioritaria.") SI NO: gaps.append("País no especificado; penalización en ubicación/modalidad.")
    # Formación: sin cambios (10/0)
    bloque = 10; SI educación obligatoria y sin título completed: bloque = 0
    score -= 10 - bloque
    reasons.append("Formación {bloque}/10: ...")
    SI bloque == 0: gaps.append("Formación: ...")
    RETORNAR {"score": max(0, score), "reasons": reasons, "gaps": gaps}

FUNCTION calcular_puntuacion(oferta, perfil):
    RETORNAR desglosar_puntuacion(oferta, perfil)["score"]

FUNCTION evaluar_oferta(oferta, perfil):
    incompatibilidad = detectar_incompatibilidad_excluyente(oferta, perfil)
    SI incompatibilidad != None:
        resultado = {recommendation: "descartada", incompatibility: incompatibilidad,
                     score: None, reasons: [], gaps: [], manual_review_priority: False}
    SI NO:
        desglose = desglosar_puntuacion(oferta, perfil)
        resultado = {recommendation: "compatible", incompatibility: None,
                     score: desglose.score, reasons: desglose.reasons,
                     gaps: desglose.gaps,
                     manual_review_priority: (país ausente AND es_remota(oferta))}
    warnings = []
    SI oferta.pais es ausente/unknown/Worldwide:
        SI es_remota(oferta): warnings.append("Oferta remota sin país especificado: revisión manual prioritaria de elegibilidad de contratación.")
        SI NO: warnings.append("País no especificado o 'Worldwide'; penalización en ubicación/modalidad y revisión manual.")
    SI idioma/nivel no explícito: warnings.append("Nivel de idioma no especificado; penalización en idiomas y revisión manual.")
    SI experiencia es None: warnings.append("Experiencia no especificada; penalización en experiencia y revisión manual.")
    SI tecnologías ausentes: warnings.append("Tecnologías no especificadas; penalización en tecnologías y revisión manual.")
    SI len(datos_ausentes(oferta)) >= 2:
        warnings.append("Posible oferta de baja calidad o falsa: faltan múltiples datos ({{datos_ausentes | join ", "}}).")
    resultado["warnings"] = warnings
    RETORNAR resultado
```

Salida de `offer add`: se guarda `work_modality` normalizado (minúsculas) o `None`; los campos opcionales no capturados permanecen en `None` (tecnologías, lista vacía) y `educacion_obligatoria` solo se guarda como `true` si se usa el flag explícito. `offer add --modalidad <remote|hybrid|onsite>`; valores inválidos se guardan como `None`/`"unknown"` (no hay validación estricta en esta iteración). Salida de `offer evaluate`:  `offer_id`, `url`, `recommendation`, `incompatibility`, `score`, `reasons`, `gaps`, `manual_review_priority`, `warnings`. En ofertas descartadas: `score: null`, `reasons: []`, `gaps: []`, `manual_review_priority: false` y el motivo en `incompatibility` (para datos insuficientes, `"Información insuficiente para evaluar"`).

## Decisiones justificadas (con alternativa descartada)

- **Lógica pura sin frameworks:** `evaluator.py` no importa FastAPI, SQLAlchemy ni Redis. Tests rápidos sin red. Alternativa: acoplar a la API desde el inicio, descartada por simplicidad modular.
- **Puntuación aditiva 40/20/20/10/10:** modelo acordado por el usuario. Alternativa: pesos configurables desde el inicio, descartada para el MVP.
- **Incompatibilidad excluyente independiente de la puntuación:** si `detectar_incompatibilidad_excluyente` devuelve un motivo, la oferta se descarta sin usar la puntuación. Alternativa: restar puntos y no descartar, descartada por la constitución (principio 3).
- **Datos `unknown` no excluyen automáticamente:** si falta país o nivel de idioma, se marca `unknown` y se añade advertencia para revisión manual. Alternativa: asumir incompatibilidad, descartada por el principio de honestidad.
- **Los datos unknown penalizan a la mitad del bloque:** cada bloque unknown pierde la mitad de sus puntos (20/40, 10/20, 10/20) y el país ausente rinde 5/10 si es remota o 0/10 si no lo es. Alternativa: dar puntos completos o descartar cualquier unknown, descartadas por inflar la puntuación o por falsos negativos.
- **`work_modality` solo decide el tratamiento del país ausente:** no penaliza cuando el país está presente. Alternativa: puntuar siempre la modalidad, descartada por no estar pedido y cambiar innecesariamente la elegibilidad.
- **"Múltiples datos ausentes" = ≥2 de los cuatro datos fundamentales:** no incluye `work_modality`. Alternativa: contar también la modalidad, descartada por mezclar un dato auxiliar con los fundamentales.
- **Orquestación pura en `evaluar_oferta`:** concentra descarte, puntuación, prioridad y advertencias; la CLI solo formatea. Alternativa: mantener la lógica de advertencias en `cli.py`, descartada por acoplar dominio y presentación.
- **Experiencia comercial separada de proyectos académicos:** `commercial_experience_months` es el único campo usado para experiencia. Alternativa: contar proyectos académicos, descartada por honestidad estricta.

## Estrategia de tests con `pytest`

- Fixtures base con perfil (`languages`, `skills`, `eligible_hiring_countries`, `commercial_experience_months`, `education`) y oferta normalizada.
- Tests de `detectar_incompatibilidad_excluyente`: idioma, país, experiencia y caso sin incompatibilidad.
- Tests de `calcular_puntuacion`: tecnología faltante (-10), diferencia de experiencia (-diff), idioma insuficiente (-20), formación obligatoria (-10), caso perfecto (100).
- Tests de `desglosar_puntuacion`: 5 motivos por bloque con puntos obtenidos/máximo, `gaps` vacíos en caso perfecto, carencias concretas en cada deducción, datos `unknown` con aviso de revisión manual, y coherencia `score == calcular_puntuacion(...)`.
- Tests de `evaluar_oferta` (nueva): información insuficiente (los 4 datos fundamentales ausentes) -> descartada, `score: None`, motivo exacto, `reasons: []`, `gaps: []`, `manual_review_priority: False`, warnings con advertencia de múltiples datos; país ausente + remota -> compatible, `manual_review_priority: True`, bloque ubicación 5/10; país ausente + no remota -> bloque ubicación 0/10, `manual_review_priority: False`; ofertas con 1 dato ausente no generan advertencia de baja calidad/falsa.
- Tests de CLI: `offer add --modalidad remote` persiste `work_modality: "remote"`; `offer evaluate` devuelve `manual_review_priority`; oferta insuficiente sale `descartada` con motivo `"Información insuficiente para evaluar"`; revisar fixtures existentes que probaban deducciones aisladas sin los cuatro datos para que sigan siendo válidos.
- Ejecutar con: `python -m pytest specs/001-perfil-evaluacion-manual/tests/ -v` (o `uv run pytest` cuando `uv` esté instalado).
