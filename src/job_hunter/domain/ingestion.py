import re
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ParsedOffer:
    title: str | None
    company: str | None
    work_modality: str | None
    country: str | None
    salary_min: int | None
    salary_max: int | None
    salary_currency: str | None
    technologies: tuple[str, ...]
    language: str | None
    language_level: str | None
    experience_months: int | None
    education_required: bool | None
    unknown_fields: tuple[str, ...]
    warnings: tuple[str, ...]
    source_text: str
    sufficient_for_evaluation: bool


@dataclass(frozen=True, slots=True)
class PreviewResult:
    parsed: ParsedOffer
    persisted: bool = False


def normalize_offer_text(raw_text: str) -> str:
    if not isinstance(raw_text, str):
        raise ValueError("El texto de la oferta debe ser una cadena")

    text = raw_text.strip()
    if not text:
        raise ValueError("El texto de la oferta no puede estar vacío")

    script_like = re.search(r"<\s*(script|style|iframe|object|embed)\b", text, re.IGNORECASE)
    if script_like:
        raise ValueError("El HTML activo no está permitido")

    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [re.sub(r"[\t ]+", " ", line).strip() for line in text.split("\n")]
    normalized_lines = [line for line in lines if line]

    if not normalized_lines:
        raise ValueError("El texto de la oferta no puede estar vacío")

    return "\n".join(normalized_lines)
