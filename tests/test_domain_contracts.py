from dataclasses import replace
from datetime import datetime, timezone


def test_profile_contract_is_pure_and_immutable():
    from job_hunter.domain.profile import Profile

    profile = Profile(
        country_of_residence="ES",
        eligible_hiring_countries=("ES", "CO"),
        work_modalities=("remote",),
        target_roles=("junior",),
        target_seniority=("junior",),
        target_schedules=("full_time",),
        education=(),
        skills=("Python",),
        languages=("English:B1",),
        commercial_experience_months=0,
        projects=(),
        updated_at=datetime(2026, 12, 29, tzinfo=timezone.utc),
    )

    updated = replace(profile, country_of_residence="CO")

    assert profile.country_of_residence == "ES"
    assert updated.country_of_residence == "CO"


def test_offer_contract_preserves_source_and_original_url():
    from job_hunter.domain.offer import Offer

    offer = Offer(
        id="O1",
        url="https://example.com/jobs/1",
        text="Junior Python",
        source="manual",
        captured_at=datetime(2026, 12, 29, tzinfo=timezone.utc),
        idioma_requerido="English",
        nivel_idioma_requerido="B1",
        pais="ES",
        experiencia_obligatoria_meses=0,
        tecnologias_requeridas=("Python",),
        educacion_obligatoria=None,
        work_modality="remote",
    )

    edited = replace(offer, text="Junior Python Developer")

    assert edited.source == "manual"
    assert edited.url == "https://example.com/jobs/1"


def test_repository_protocols_exist():
    from job_hunter.ports.repositories import OfferRepository, ProfileRepository

    assert hasattr(ProfileRepository, "get")
    assert hasattr(ProfileRepository, "save")
    assert hasattr(ProfileRepository, "delete")
    assert hasattr(OfferRepository, "create")
    assert hasattr(OfferRepository, "list")
    assert hasattr(OfferRepository, "get")
    assert hasattr(OfferRepository, "update")
    assert hasattr(OfferRepository, "delete")
