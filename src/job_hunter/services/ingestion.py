from collections.abc import Callable
from datetime import datetime, timezone

from job_hunter.domain.ingestion import PreviewResult, parse_offer_text
from job_hunter.domain.offer import Offer


DEFAULT_SKILL_CATALOG = (
    ("python", ("Python",)),
    ("django", ("Django",)),
    ("postgresql", ("PostgreSQL", "Postgres")),
)


class ImportResult:
    def __init__(self, offer: Offer, persisted: bool) -> None:
        self.offer = offer
        self.persisted = persisted


class IngestionService:
    def __init__(
        self,
        offer_repository,
        skill_catalog=DEFAULT_SKILL_CATALOG,
        clock: Callable[[], datetime] | None = None,
    ) -> None:
        self._offer_repository = offer_repository
        self._skill_catalog = skill_catalog
        self._clock = clock or (lambda: datetime.now(timezone.utc))

    def preview(self, raw_text: str, url: str | None = None) -> PreviewResult:
        del url
        parsed = parse_offer_text(raw_text, self._skill_catalog)
        return PreviewResult(parsed=parsed, persisted=False)

    def import_save(self, raw_text: str, url: str | None = None) -> ImportResult:
        parsed = parse_offer_text(raw_text, self._skill_catalog)

        if url:
            for existing in self._offer_repository.list():
                if existing.url == url:
                    return ImportResult(existing, persisted=False)

        offer_id = f"O{len(self._offer_repository.list()) + 1}"
        offer = Offer(
            id=offer_id,
            url=url or "",
            text=parsed.source_text,
            source="manual",
            captured_at=self._clock(),
            idioma_requerido=parsed.language,
            nivel_idioma_requerido=parsed.language_level,
            pais=parsed.country,
            experiencia_obligatoria_meses=parsed.experience_months,
            tecnologias_requeridas=parsed.technologies,
            educacion_obligatoria=parsed.education_required,
            work_modality=parsed.work_modality,
        )
        created = self._offer_repository.create(offer)
        return ImportResult(created, persisted=True)
