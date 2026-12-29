from datetime import datetime, timezone


def make_profile(**overrides):
    from job_hunter.domain.profile import Profile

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
    from job_hunter.domain.offer import Offer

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


def test_profile_repository_crud(tmp_path):
    from job_hunter.infrastructure.sqlite import create_sqlite_engine
    from job_hunter.infrastructure.sqlalchemy_repositories import SqlAlchemyProfileRepository

    engine = create_sqlite_engine(tmp_path / "profile.sqlite3")
    repository = SqlAlchemyProfileRepository(engine)

    saved = repository.save(make_profile())
    assert saved.country_of_residence == "ES"
    assert repository.get().country_of_residence == "ES"

    repository.save(make_profile(country_of_residence="CO"))
    assert repository.get().country_of_residence == "CO"

    repository.delete()
    assert repository.get() is None


def test_offer_repository_crud_and_preserves_source_url(tmp_path):
    from dataclasses import replace

    from job_hunter.infrastructure.sqlite import create_sqlite_engine
    from job_hunter.infrastructure.sqlalchemy_repositories import SqlAlchemyOfferRepository

    engine = create_sqlite_engine(tmp_path / "offers.sqlite3")
    repository = SqlAlchemyOfferRepository(engine)

    created = repository.create(make_offer())
    assert repository.get("O1") == created
    assert repository.list() == (created,)

    edited = replace(created, text="Junior Python Developer")
    updated = repository.update(edited)

    assert updated.source == "manual"
    assert updated.url == "https://example.com/jobs/1"

    repository.delete("O1")
    assert repository.get("O1") is None
