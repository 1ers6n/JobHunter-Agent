from dataclasses import replace
from datetime import datetime, timezone

from job_hunter.domain.offer import Offer


def make_offer(**overrides):
    data = {
        "id": "O1",
        "url": "https://example.com/jobs/1",
        "text": "Junior Python",
        "source": "manual",
        "captured_at": datetime(2026, 12, 29, tzinfo=timezone.utc),
        "idioma_requerido": "English",
        "nivel_idioma_requerido": "B1",
        "pais": "ES",
        "experiencia_obligatoria_meses": 0,
        "tecnologias_requeridas": ("Python",),
        "educacion_obligatoria": None,
        "work_modality": "remote",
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

    def update(self, offer):
        self.offers[offer.id] = offer
        return offer

    def delete(self, offer_id):
        self.offers.pop(offer_id, None)


def test_offer_create_list_get_update_and_delete():
    from job_hunter.services.offer import OfferNotFoundError, OfferService

    repository = FakeOfferRepository()
    service = OfferService(repository)

    created = service.create_offer(make_offer())
    assert service.list_offers() == (created,)
    assert service.get_offer("O1") == created

    edited = replace(created, text="Junior Python Developer")
    updated = service.update_offer("O1", edited)

    assert updated.text == "Junior Python Developer"
    assert updated.source == "manual"
    assert updated.url == "https://example.com/jobs/1"

    service.delete_offer("O1")
    assert service.list_offers() == ()


def test_offer_not_found_returns_error():
    from job_hunter.services.offer import OfferNotFoundError, OfferService

    service = OfferService(FakeOfferRepository())

    try:
        service.get_offer("missing")
    except OfferNotFoundError:
        pass
    else:
        raise AssertionError("Expected OfferNotFoundError")


def test_update_preserves_source_and_original_url():
    from job_hunter.services.offer import OfferService

    repository = FakeOfferRepository()
    service = OfferService(repository)
    original = service.create_offer(make_offer())

    edited = replace(original, text="Updated text")
    updated = service.update_offer("O1", edited)

    assert updated.source == original.source
    assert updated.url == original.url
