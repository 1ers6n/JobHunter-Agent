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


_CURRENCY_CODES = {"EUR", "USD", "GBP", "JPY", "COP"}


def _parse_salary_number(value: str) -> int:
    clean = value.replace(",", "").strip()
    if re.search(r"k\b", clean, re.IGNORECASE):
        number = float(re.search(r"[0-9]+(?:\.[0-9]+)?", clean).group(0))
        return int(number * 1000)
    return int(float(clean) if "." in clean else clean)


def extract_salary(raw_text: str) -> tuple[int | None, int | None, str | None]:
    text = normalize_offer_text(raw_text)

    salary_match = re.search(
        r"(?im)^\s*(?:salary|compensation|remuneración|salario)\s*:\s*(.+?)\s*$",
        text,
    )
    if not salary_match:
        return None, None, None

    value = salary_match.group(1).strip()

    currency = None
    for code in _CURRENCY_CODES:
        if re.search(rf"(?<![A-Za-z]){code}(?![A-Za-z])", value, re.IGNORECASE):
            currency = code
            break
    if "€" in value:
        currency = "EUR"
    elif "$" in value:
        currency = "USD"
    elif "£" in value:
        currency = "GBP"

    numbers = re.findall(r"(?:[0-9]{1,3}(?:,[0-9]{3})+(?:\.[0-9]+)?|[0-9]+(?:\.[0-9]+)?)(?:[kKmM])?", value)
    numbers = [item for item in numbers if re.search(r"[0-9]", item)]

    if not currency or not numbers:
        return None, None, None

    parsed_numbers = [_parse_salary_number(item) for item in numbers[:2]]

    if re.search(r"\b(?:up to|maximum|max|hasta)\b", value, re.IGNORECASE):
        return None, parsed_numbers[0], currency
    if re.search(r"\b(?:from|minimum|min|desde)\b", value, re.IGNORECASE):
        return parsed_numbers[0], None, currency

    if len(parsed_numbers) >= 2:
        return min(parsed_numbers), max(parsed_numbers), currency

    return parsed_numbers[0], parsed_numbers[0], currency


def extract_technologies(
    raw_text: str,
    catalog: tuple[tuple[str, tuple[str, ...]], ...],
) -> tuple[str, ...]:
    text = normalize_offer_text(raw_text).lower()
    found: list[str] = []

    for _key, aliases in catalog:
        aliases_in_text = [alias for alias in aliases if re.search(rf"(?<!\w){re.escape(alias.lower())}(?!\w)", text)]
        if aliases_in_text:
            canonical = aliases[0]
            if canonical not in found:
                found.append(canonical)

    return tuple(found)


_LANGUAGE_NAMES = ("English", "Spanish", "Español")
_CEFR_LEVELS = ("A1", "A2", "B1", "B2", "C1", "C2", "Native")


def extract_language_and_experience(
    raw_text: str,
) -> tuple[str | None, str | None, int | None]:
    text = normalize_offer_text(raw_text)

    language = None
    for language_name in _LANGUAGE_NAMES:
        if re.search(rf"(?<!\w){re.escape(language_name)}(?!\w)", text, re.IGNORECASE):
            language = "Spanish" if language_name.lower() in {"español", "spanish"} else language_name
            break

    level = None
    level_match = re.search(r"(?<![A-Za-z0-9])([ABC][12]|C2|Native)(?![A-Za-z0-9])", text, re.IGNORECASE)
    if level_match:
        level = level_match.group(1)
        level = "Native" if level.lower() == "native" else level.upper()

    experience = None
    experience_match = re.search(
        r"(?i)(?:experience|experiencia)\s*:\s*([0-9]+)\s*(years?|años?|months?|meses?)",
        text,
    )
    if experience_match:
        amount = int(experience_match.group(1))
        unit = experience_match.group(2).lower()
        experience = amount * 12 if unit.startswith(("year", "año")) else amount

    return language, level, experience


def extract_education_and_sufficiency(
    raw_text: str,
    *,
    technologies: tuple[str, ...],
    experience_months: int | None,
    language: str | None,
    country: str | None,
) -> tuple[bool | None, bool]:
    text = normalize_offer_text(raw_text)

    education = None
    if re.search(r"(?i)(?:no degree|without degree|no bachelor|sin título|sin titulo)\s*(?:required|needed)?", text):
        education = False
    elif re.search(r"(?i)(?:bachelor|degree|título|titulo).*?(?:required|obligatorio|required)", text):
        education = True

    sufficient = bool(technologies or experience_months is not None or language is not None or country is not None)
    return education, sufficient


def parse_offer_text(
    raw_text: str,
    skill_catalog: tuple[tuple[str, tuple[str, ...]], ...],
) -> ParsedOffer:
    source_text = normalize_offer_text(raw_text)
    title, company = extract_title_and_company(source_text)
    work_modality, country = extract_modality_and_country(source_text)
    salary_min, salary_max, salary_currency = extract_salary(source_text)
    technologies = extract_technologies(source_text, skill_catalog)
    language, language_level, experience_months = extract_language_and_experience(source_text)
    education_required, sufficient = extract_education_and_sufficiency(
        source_text,
        technologies=technologies,
        experience_months=experience_months,
        language=language,
        country=country,
    )

    unknown_fields: list[str] = []
    if title is None:
        unknown_fields.append("title")
    if company is None:
        unknown_fields.append("company")
    if work_modality is None:
        unknown_fields.append("work_modality")
    if country is None:
        unknown_fields.append("country")
    if salary_min is None and salary_max is None:
        unknown_fields.append("salary")
    if salary_currency is None:
        unknown_fields.append("salary_currency")
    if not technologies:
        unknown_fields.append("technologies")
    if language is None:
        unknown_fields.append("language")
    if language_level is None:
        unknown_fields.append("language_level")
    if experience_months is None:
        unknown_fields.append("experience_months")
    if education_required is None:
        unknown_fields.append("education_required")

    warnings = tuple(
        f"Dato desconocido: {field}. No se encontró evidencia explícita."
        for field in unknown_fields
    )

    return ParsedOffer(
        title=title,
        company=company,
        work_modality=work_modality,
        country=country,
        salary_min=salary_min,
        salary_max=salary_max,
        salary_currency=salary_currency,
        technologies=technologies,
        language=language,
        language_level=language_level,
        experience_months=experience_months,
        education_required=education_required,
        unknown_fields=tuple(unknown_fields),
        warnings=warnings,
        source_text=source_text,
        sufficient_for_evaluation=sufficient,
    )
