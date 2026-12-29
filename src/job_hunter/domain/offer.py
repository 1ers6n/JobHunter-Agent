from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class Offer:
    id: str
    url: str
    text: str
    source: str
    captured_at: datetime
    idioma_requerido: str | None
    nivel_idioma_requerido: str | None
    pais: str | None
    experiencia_obligatoria_meses: int | None
    tecnologias_requeridas: tuple[str, ...]
    educacion_obligatoria: bool | None
    work_modality: str | None
