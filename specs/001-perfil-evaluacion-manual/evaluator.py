"""Lógica determinista de evaluación para la Spec 001."""

from typing import Any, Optional

_CEFR_ORDER = {"a1": 1, "a2": 2, "b1": 3, "b2": 4, "c1": 5, "c2": 6, "native": 7}
_UNKNOWN_VALUES = {"", "unknown", "worldwide", "none", "null"}


def _clean(value: Any) -> str:
    return str(value).strip() if value is not None else ""


def _is_known(value: Any) -> bool:
    return _clean(value).lower() not in _UNKNOWN_VALUES


def _is_known_country(pais: Any) -> bool:
    return _is_known(pais)


def _eligible_countries(perfil: dict[str, Any]) -> set[str]:
    return {
        _clean(country).upper()
        for country in perfil.get("eligible_hiring_countries", [])
    }


def _find_language_level(perfil: dict[str, Any], language: str) -> Optional[str]:
    language_norm = _clean(language).lower()
    levels = [
        _clean(item.get("level")).lower()
        for item in perfil.get("languages", [])
        if _clean(item.get("language")).lower() == language_norm
    ]
    if not levels:
        return None
    return max(levels, key=lambda level: _CEFR_ORDER.get(level, 0))


def _display_level(level: Optional[str]) -> str:
    if level is None:
        return "sin nivel registrado"
    return level if level == "native" else level.upper()


def _language_requirement_missing(oferta: dict[str, Any], perfil: dict[str, Any]) -> bool:
    idioma = oferta.get("idioma_requerido")
    nivel = _clean(oferta.get("nivel_idioma_requerido")).lower()
    if not _is_known(idioma) or nivel not in _CEFR_ORDER:
        return False
    perfil_level = _find_language_level(perfil, idioma)
    if perfil_level is None:
        return True
    return _CEFR_ORDER.get(perfil_level, 0) < _CEFR_ORDER[nivel]


def _datos_fundamentales_ausentes(oferta: dict[str, Any]) -> list[str]:
    """Devuelve lista de datos fundamentales ausentes/unknown."""
    ausentes = []
    # Tecnologías: ausentes si la lista está vacía o es None
    tecnologias = oferta.get("tecnologias_requeridas", [])
    if not tecnologias:
        ausentes.append("tecnologías")
    # Experiencia: ausente si es None
    if oferta.get("experiencia_obligatoria_meses") is None:
        ausentes.append("experiencia")
    # Idioma: ausente si no es conocido o nivel no es CEFR
    idioma = oferta.get("idioma_requerido")
    nivel = _clean(oferta.get("nivel_idioma_requerido")).lower()
    if not _is_known(idioma) or nivel not in _CEFR_ORDER:
        ausentes.append("idioma")
    # País: ausente si no es conocido (None, "", "unknown", "Worldwide")
    pais = oferta.get("pais")
    if not _is_known_country(pais):
        ausentes.append("país")
    return ausentes


def _es_remota(oferta: dict[str, Any]) -> bool:
    """Decide si la oferta es remota basándose en work_modality."""
    modality = oferta.get("work_modality")
    if modality is None:
        return False
    return _clean(modality).lower() == "remote"


def detectar_incompatibilidad_excluyente(
    oferta: dict[str, Any], perfil: dict[str, Any]
) -> Optional[str]:
    """Devuelve el motivo de incompatibilidad excluyente o None si no hay."""
    # 1. Si faltan los 4 datos fundamentales, información insuficiente
    ausentes = _datos_fundamentales_ausentes(oferta)
    if len(ausentes) == 4:
        return "Información insuficiente para evaluar"

    # 2. Idioma: solo si la oferta especifica idioma y nivel
    if oferta.get("idioma_requerido") and _is_known(oferta.get("idioma_requerido")):
        nivel = _clean(oferta.get("nivel_idioma_requerido")).lower()
        if nivel in _CEFR_ORDER:
            if _language_requirement_missing(oferta, perfil):
                return "idioma"

    # 3. Ubicación: solo si la oferta especifica un país conocido
    pais = oferta.get("pais")
    if _is_known_country(pais) and _clean(pais).upper() not in _eligible_countries(perfil):
        return "ubicación"

    # 4. Experiencia obligatoria
    experiencia_requerida = oferta.get("experiencia_obligatoria_meses")
    experiencia_perfil = perfil.get("commercial_experience_months") or 0
    if experiencia_requerida is not None and experiencia_requerida > experiencia_perfil:
        return "experiencia"

    return None


def desglosar_puntuacion(
    oferta: dict[str, Any], perfil: dict[str, Any]
) -> dict[str, Any]:
    """Calcula la puntuación y su desglose por bloque (modelo 40/20/20/10/10)."""
    # Si faltan los 4 datos fundamentales, info insuficiente -> score None
    ausentes = _datos_fundamentales_ausentes(oferta)
    if len(ausentes) == 4:
        return {"score": None, "reasons": [], "gaps": [], "warnings": []}

    reasons: list[str] = []
    gaps: list[str] = []

    # --- Tecnologías ---
    tecnologias = oferta.get("tecnologias_requeridas", [])
    if not tecnologias:
        # Sin tecnologías -> 20/40
        tech_points = 20
        reasons.append("Tecnologías 20/40: sin tecnologías requeridas.")
    else:
        skills = {_clean(item.get("name")).lower() for item in perfil.get("skills", [])}
        requeridas = list(tecnologias)
        faltantes = [tech for tech in requeridas if _clean(tech).lower() not in skills]
        tech_points = 40 - min(40, 10 * len(faltantes))
        if not faltantes:
            reasons.append(
                f"Tecnologías 40/40: todas cubiertas ({len(requeridas)}/{len(requeridas)})."
            )
        else:
            cubiertas = len(requeridas) - len(faltantes)
            reasons.append(
                f"Tecnologías {tech_points}/40: faltan {', '.join(faltantes)} "
                f"({cubiertas}/{len(requeridas)} cubiertas)."
            )
            gaps.extend(f"Falta tecnología: {tech}." for tech in faltantes)

    # --- Experiencia ---
    experiencia_requerida = oferta.get("experiencia_obligatoria_meses")
    if experiencia_requerida is None:
        # Sin experiencia -> 10/20
        exp_points = 10
        reasons.append("Experiencia 10/20: sin experiencia especificada.")
        gaps.append("Falta experiencia: no especificada.")
    else:
        experiencia_perfil = perfil.get("commercial_experience_months") or 0
        diff = max(0, experiencia_requerida - experiencia_perfil)
        exp_points = 20 - min(20, diff)
        if diff > 0:
            reasons.append(
                f"Experiencia {exp_points}/20: requiere {experiencia_requerida} meses "
                f"y el perfil acredita {experiencia_perfil} (faltan {diff})."
            )
            gaps.append(
                f"Faltan {diff} meses de experiencia comercial "
                f"({experiencia_perfil}/{experiencia_requerida})."
            )
        else:
            reasons.append(
                f"Experiencia 20/20: requiere {experiencia_requerida} meses "
                f"y el perfil acredita {experiencia_perfil}."
            )
        exp_points = max(0, 20 - diff)  # Ensure non-negative

    # --- Idiomas ---
    idioma = oferta.get("idioma_requerido")
    nivel = _clean(oferta.get("nivel_idioma_requerido")).lower()
    if not _is_known(idioma) or nivel not in _CEFR_ORDER:
        # Sin idioma o nivel -> 10/20
        lang_points = 10
        reasons.append(
            "Idiomas 10/20: requisito de idioma no especificado; revisión manual."
        )
        gaps.append("Idioma: no especificado; revisión manual.")
    else:
        perfil_level = _find_language_level(perfil, idioma)
        if _language_requirement_missing(oferta, perfil):
            lang_points = 0
            reasons.append(
                f"Idiomas 0/20: requiere {_clean(idioma)} {nivel.upper()} "
                "y el perfil no lo cubre."
            )
            gaps.append(
                f"Idioma: se requiere {_clean(idioma)} {nivel.upper()} "
                f"y el perfil tiene {_display_level(perfil_level)}."
            )
        else:
            lang_points = 20
            reasons.append(
                f"Idiomas 20/20: requiere {_clean(idioma)} {nivel.upper()}; "
                f"perfil {_display_level(perfil_level)}."
            )

    # --- Ubicación/modalidad ---
    pais = oferta.get("pais")
    if not _is_known_country(pais):
        # País ausente
        if _es_remota(oferta):
            # País ausente + remota -> 5/10
            loc_points = 5
            reasons.append(
                f"Ubicación {loc_points}/10: país no especificado; revisión manual prioritaria."
            )
            gaps.append(
                "País no especificado en oferta remota; revisión manual prioritaria."
            )
        else:
            # País ausente + no remota -> 0/10
            loc_points = 0
            reasons.append(
                f"Ubicación {loc_points}/10: país no especificado; penalización."
            )
            gaps.append(
                "País no especificado; penalización en ubicación/modalidad."
            )
    else:
        # País conocido
        if _clean(pais).upper() in _eligible_countries(perfil):
            loc_points = 10
            reasons.append(f"Ubicación 10/10: {_clean(pais).upper()} es elegible.")
        else:
            loc_points = 0
            reasons.append(f"Ubicación 0/10: {_clean(pais).upper()} no es elegible.")
            gaps.append(
                f"Ubicación: {_clean(pais).upper()} no está en eligible_hiring_countries."
            )

    # --- Formación ---
    if not oferta.get("educacion_obligatoria"):
        edu_points = 10
        reasons.append("Formación 10/10: no se exige formación completada.")
    else:
        has_completed = any(
            _clean(item.get("status")).lower() == "completed"
            for item in perfil.get("education", [])
        )
        if has_completed:
            edu_points = 10
            reasons.append(
                "Formación 10/10: se exige formación completada y el perfil "
                "tiene un título completado."
            )
        else:
            edu_points = 0
            reasons.append(
                "Formación 0/10: se exige formación completada y el perfil "
                "no tiene ningún título completado."
            )
            gaps.append(
                "Formación: se exige un título completado y el perfil no tiene ninguno."
            )

    total = tech_points + exp_points + lang_points + loc_points + edu_points
    warnings = []
    if len(ausentes) >= 2:
        missing_list = ", ".join(ausentes)
        warnings.append(
            f"Posible oferta de baja calidad o falsa: faltan múltiples datos ({missing_list})."
        )

    return {
        "score": max(0, total),
        "reasons": reasons,
        "gaps": gaps,
        "warnings": warnings,
    }


def calcular_puntuacion(oferta: dict[str, Any], perfil: dict[str, Any]) -> int:
    """Calcula la puntuación de compatibilidad entre 0 y 100 (modelo 40/20/20/10/10)."""
    desglose = desglosar_puntuacion(oferta, perfil)
    if desglose["score"] is None:
        return 0  # or maybe 0 is fine for this case
    return int(desglose["score"])


def evaluar_oferta(oferta: dict[str, Any], perfil: dict[str, Any]) -> dict[str, Any]:
    """Orquesta descarte, puntuación, prioridad y advertencias."""
    incompatibilidad = detectar_incompatibilidad_excluyente(oferta, perfil)
    if incompatibilidad is not None:
        return {
            "recommendation": "descartada",
            "incompatibility": incompatibilidad,
            "score": None,
            "reasons": [],
            "gaps": [],
            "manual_review_priority": False,
            "warnings": [],
        }

    desglose = desglosar_puntuacion(oferta, perfil)
    manual_review_priority = "país" in _datos_fundamentales_ausentes(oferta) and _es_remota(oferta)

    warnings = desglose.get("warnings", [])

    return {
        "recommendation": "compatible",
        "incompatibility": None,
        "score": desglose["score"],
        "reasons": desglose["reasons"],
        "gaps": desglose["gaps"],
        "manual_review_priority": manual_review_priority,
        "warnings": warnings,
    }