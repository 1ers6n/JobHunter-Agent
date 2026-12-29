from dataclasses import dataclass

from job_hunter.domain.offer import Offer
from job_hunter.domain.profile import Profile

_CEFR_ORDER = {"a1": 1, "a2": 2, "b1": 3, "b2": 4, "c1": 5, "c2": 6, "native": 7}
_UNKNOWN_VALUES = {"", "unknown", "worldwide", "none", "null"}


@dataclass(frozen=True, slots=True)
class EvaluationResult:
    recommendation: str
    incompatibility: str | None
    score: int | None
    reasons: tuple[str, ...]
    gaps: tuple[str, ...]
    manual_review_priority: bool
    warnings: tuple[str, ...]


def _known(value: str | None) -> bool:
    return value is not None and value.strip().lower() not in _UNKNOWN_VALUES


def _missing_fundamental_data(offer: Offer) -> list[str]:
    missing: list[str] = []
    if not offer.tecnologias_requeridas:
        missing.append("tecnologías")
    if offer.experiencia_obligatoria_meses is None:
        missing.append("experiencia")
    level = (offer.nivel_idioma_requerido or "").strip().lower()
    if not _known(offer.idioma_requerido) or level not in _CEFR_ORDER:
        missing.append("idioma")
    if not _known(offer.pais):
        missing.append("país")
    return missing


def _profile_language_level(profile: Profile, language: str) -> str | None:
    language = language.strip().lower()
    levels: list[str] = []
    for item in profile.languages:
        try:
            name, level = item.rsplit(":", 1)
        except ValueError:
            continue
        if name.strip().lower() == language:
            levels.append(level.strip().lower())
    if not levels:
        return None
    return max(levels, key=lambda level: _CEFR_ORDER.get(level, 0))


def evaluate_offer(offer: Offer, profile: Profile) -> EvaluationResult:
    missing = _missing_fundamental_data(offer)

    if len(missing) == 4:
        return EvaluationResult(
            recommendation="descartada",
            incompatibility="Información insuficiente para evaluar",
            score=None,
            reasons=(),
            gaps=(),
            manual_review_priority=False,
            warnings=(),
        )

    if offer.idioma_requerido and _known(offer.idioma_requerido):
        level = (offer.nivel_idioma_requerido or "").strip().lower()
        if level in _CEFR_ORDER:
            profile_level = _profile_language_level(profile, offer.idioma_requerido)
            if profile_level is None or _CEFR_ORDER[profile_level] < _CEFR_ORDER[level]:
                return EvaluationResult("descartada", "idioma", None, (), (), False, ())

    if _known(offer.pais):
        eligible = {country.strip().upper() for country in profile.eligible_hiring_countries}
        if (offer.pais or "").strip().upper() not in eligible:
            return EvaluationResult("descartada", "ubicación", None, (), (), False, ())

    if (
        offer.experiencia_obligatoria_meses is not None
        and offer.experiencia_obligatoria_meses > profile.commercial_experience_months
    ):
        return EvaluationResult("descartada", "experiencia", None, (), (), False, ())

    reasons: list[str] = []
    gaps: list[str] = []

    if offer.tecnologias_requeridas:
        profile_skills = {skill.strip().lower() for skill in profile.skills}
        missing_technologies = [
            technology
            for technology in offer.tecnologias_requeridas
            if technology.strip().lower() not in profile_skills
        ]
        tech_points = 40 - min(40, 10 * len(missing_technologies))
        if missing_technologies:
            gaps.extend(f"Falta tecnología: {technology}." for technology in missing_technologies)
        reasons.append(f"Tecnologías {tech_points}/40")
    else:
        tech_points = 20
        reasons.append("Tecnologías 20/40: sin tecnologías requeridas.")

    if offer.experiencia_obligatoria_meses is None:
        experience_points = 10
        reasons.append("Experiencia 10/20: sin experiencia especificada.")
    else:
        difference = max(
            0,
            offer.experiencia_obligatoria_meses - profile.commercial_experience_months,
        )
        experience_points = 20 - min(20, difference)
        reasons.append(f"Experiencia {experience_points}/20")

    level = (offer.nivel_idioma_requerido or "").strip().lower()
    if not _known(offer.idioma_requerido) or level not in _CEFR_ORDER:
        language_points = 10
        reasons.append("Idiomas 10/20: requisito de idioma no especificado.")
    else:
        profile_level = _profile_language_level(profile, offer.idioma_requerido or "")
        language_points = (
            20
            if profile_level is not None
            and _CEFR_ORDER[profile_level] >= _CEFR_ORDER[level]
            else 0
        )
        reasons.append(f"Idiomas {language_points}/20")

    if not _known(offer.pais):
        if (offer.work_modality or "").strip().lower() == "remote":
            location_points = 5
            reasons.append("Ubicación 5/10: país no especificado; revisión prioritaria.")
            gaps.append("País no especificado en oferta remota; revisión manual prioritaria.")
        else:
            location_points = 0
            reasons.append("Ubicación 0/10: país no especificado.")
    else:
        eligible = {country.strip().upper() for country in profile.eligible_hiring_countries}
        location_points = 10 if (offer.pais or "").strip().upper() in eligible else 0
        reasons.append(f"Ubicación {location_points}/10")

    education_points = 10
    if offer.educacion_obligatoria:
        completed = any(
            isinstance(item, dict) and str(item.get("status", "")).lower() == "completed"
            for item in profile.education
        )
        education_points = 10 if completed else 0
    reasons.append(f"Formación {education_points}/10")

    score = tech_points + experience_points + language_points + location_points + education_points
    warnings: tuple[str, ...] = ()
    if len(missing) >= 2:
        warnings = (
            f"Posible oferta de baja calidad o falsa: faltan múltiples datos ({', '.join(missing)}).",
        )

    return EvaluationResult(
        recommendation="compatible",
        incompatibility=None,
        score=max(0, score),
        reasons=tuple(reasons),
        gaps=tuple(gaps),
        manual_review_priority="país" in missing
        and (offer.work_modality or "").strip().lower() == "remote",
        warnings=warnings,
    )
