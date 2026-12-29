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


def extract_title_and_company(raw_text: str) -> tuple[str | None, str | None]:
    text = normalize_offer_text(raw_text)

    title_match = re.search(
        r"(?im)^\s*(?:job\s*title|position|role|puesto)\s*:\s*(.+?)\s*$",
        text,
    )
    company_match = re.search(
        r"(?im)^\s*(?:company|employer|empresa)\s*:\s*(.+?)\s*$",
        text,
    )

    title = title_match.group(1).strip() if title_match else None
    company = company_match.group(1).strip() if company_match else None

    if title == "":
        title = None
    if company == "":
        company = None

    return title, company


_COUNTRY_NAMES = {
    "spain": "ES",
    "españa": "ES",
    "colombia": "CO",
    "united states": "US",
    "usa": "US",
}


def extract_modality_and_country(raw_text: str) -> tuple[str | None, str | None]:
    text = normalize_offer_text(raw_text)

    modality_match = re.search(
        r"(?im)^\s*(?:work\s*(?:mode|modality)|modality|modalidad)\s*:\s*(.+?)\s*$",
        text,
    )
    modality = None
    if modality_match:
        value = modality_match.group(1).strip().lower()
        if re.search(r"\b(remote|remoto|fully remote)\b", value):
            modality = "remote"
        elif re.search(r"\b(hybrid|híbrido|hibrido)\b", value):
            modality = "hybrid"
        elif re.search(r"\b(onsite|on-site|presencial)\b", value):
            modality = "onsite"

    location_match = re.search(
        r"(?im)^\s*(?:location|hiring country|country|país|ubicación)\s*:\s*(.+?)\s*$",
        text,
    )
    country = None
    if location_match:
        value = location_match.group(1).strip()

        code_match = re.search(r"(?<![A-Za-z])([A-Z]{2})(?![A-Za-z])", value)
        if code_match:
            country = code_match.group(1)
        else:
            country = _COUNTRY_NAMES.get(value.lower())

    return modality, country
