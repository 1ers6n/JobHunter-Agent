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
