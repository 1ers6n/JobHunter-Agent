from datetime import datetime, timezone


def make_offer_from_import(**overrides):
    from job_hunter.domain.offer import Offer

    data = {
        "id": "O1",
        "url": "https://example.com/jobs/1",
        "text": "Junior Python",
        "source": "manual",
        "captured_at": datetime(2026, 12, 30, tzinfo=timezone.utc),
        "idioma_requerido": None,
        "nivel_idioma_requerido": None,
        "pais": None,
        "experiencia_obligatoria_meses": None,
        "tecnologias_requeridas": ("Python",),
        "educacion_obligatoria": None,
        "work_modality": None,
    }
    data.update(overrides)
    return Offer(**data)


class FakeOfferRepository:
    def __init__(self):
        self.offers = {}

    def create(self, offer):
        self.offers[offer.id] = offer
        return offer

    def list(self):
        return tuple(self.offers.values())

    def get(self, offer_id):
        return self.offers.get(offer_id)


def test_preview_does_not_write_repository():
    from job_hunter.services.ingestion import IngestionService

    repository = FakeOfferRepository()
    service = IngestionService(repository)

    preview = service.preview("Job Title: Junior Python Developer\nRequired: Python")

    assert preview.persisted is False
    assert repository.offers == {}


def test_import_save_persists_source_text_and_url():
    from job_hunter.services.ingestion import IngestionService

    repository = FakeOfferRepository()
    service = IngestionService(repository)

    imported = service.import_save(
        "Job Title: Junior Python Developer\nRequired: Python",
        url="https://example.com/jobs/1",
    )

    assert imported.persisted is True
    assert imported.offer.source == "manual"
    assert imported.offer.url == "https://example.com/jobs/1"
    assert imported.offer.text.startswith("Job Title:")


def test_duplicate_url_is_not_created_twice():
    from job_hunter.services.ingestion import IngestionService

    repository = FakeOfferRepository()
    existing = make_offer_from_import()
    repository.create(existing)
    service = IngestionService(repository)

    imported = service.import_save(
        "Required: Python",
        url="https://example.com/jobs/1",
    )

    assert imported.offer == existing
    assert len(repository.offers) == 1
