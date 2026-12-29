from datetime import datetime, timezone

from job_hunter.domain.offer import Offer
from job_hunter.domain.profile import Profile


def make_profile(**overrides):
    data = {
        "country_of_residence": "ES",
        "eligible_hiring_countries": ("ES", "CO"),
        "work_modalities": ("remote",),
        "target_roles": ("junior",),
        "target_seniority": ("junior",),
        "target_schedules": ("full_time",),
        "education": (),
        "skills": ("Python",),
        "languages": ("English:B1",),
        "commercial_experience_months": 0,
        "projects": (),
        "updated_at": datetime(2026, 12, 29, tzinfo=timezone.utc),
    }
    data.update(overrides)
    return Profile(**data)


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


class FakeProfileRepository:
    def __init__(self, profile):
        self.profile = profile

    def get(self):
        return self.profile

    def save(self, profile):
        self.profile = profile
        return profile

    def delete(self):
        self.profile = None


class FakeOfferRepository:
    def __init__(self, offer):
        self.offer = offer

    def create(self, offer):
        self.offer = offer
        return offer

    def list(self):
        return (self.offer,) if self.offer is not None else ()

    def get(self, offer_id):
        return self.offer if self.offer is not None and self.offer.id == offer_id else None

    def update(self, offer):
        self.offer = offer
        return offer

    def delete(self, offer_id):
        if self.offer is not None and self.offer.id == offer_id:
            self.offer = None


def test_evaluate_offer_requires_profile():
    from job_hunter.services.evaluation import EvaluationService, ProfileRequiredError

    service = EvaluationService(FakeProfileRepository(None), FakeOfferRepository(make_offer()))

    try:
        service.evaluate_offer("O1")
    except ProfileRequiredError:
        pass
    else:
        raise AssertionError("Expected ProfileRequiredError")


def test_evaluate_offer_with_vigente_profile_and_offer():
    from job_hunter.services.evaluation import EvaluationService

    service = EvaluationService(
        FakeProfileRepository(make_profile()),
        FakeOfferRepository(make_offer()),
    )

    result = service.evaluate_offer("O1")

    assert result.recommendation == "compatible"
    assert result.score == 100


def test_evaluation_is_recalculated_after_profile_change():
    from job_hunter.services.evaluation import EvaluationService

    profile_repository = FakeProfileRepository(make_profile())
    offer_repository = FakeOfferRepository(make_offer(pais=None, work_modality="remote"))
    service = EvaluationService(profile_repository, offer_repository)

    first = service.evaluate_offer("O1")
    profile_repository.save(make_profile(country_of_residence="CO"))
    second = service.evaluate_offer("O1")

    assert first.score == second.score == 95
    assert offer_repository.offer is not None
