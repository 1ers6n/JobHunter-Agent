from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass(frozen=True, slots=True)
class Profile:
    country_of_residence: str
    eligible_hiring_countries: tuple[str, ...]
    work_modalities: tuple[str, ...]
    target_roles: tuple[str, ...]
    target_seniority: tuple[str, ...]
    target_schedules: tuple[str, ...]
    education: tuple[dict[str, Any], ...]
    skills: tuple[str, ...]
    languages: tuple[str, ...]
    commercial_experience_months: int
    projects: tuple[dict[str, Any], ...]
    updated_at: datetime
