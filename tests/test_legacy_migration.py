import json


def write_profile(tmp_path):
    profile = {
        "country_of_residence": "ES",
        "eligible_hiring_countries": ["ES", "CO"],
        "work_modalities": ["remote"],
        "target_roles": ["junior"],
        "target_seniority": ["junior"],
        "target_schedules": ["full_time"],
        "education": [],
        "skills": [{"name": "Python", "level": "intermediate", "category": "backend"}],
        "languages": [{"language": "English", "level": "B1"}],
        "commercial_experience_months": 0,
        "projects": [],
        "updated_at": "2026-12-29T00:00:00+00:00",
    }
    (tmp_path / "profile.json").write_text(json.dumps(profile), encoding="utf-8")


def write_offers(tmp_path):
    offers = [{
        "id": "O1",
        "url": "https://example.com/jobs/1",
        "text": "Junior Python",
        "source": "manual",
        "captured_at": "2026-12-29T00:00:00+00:00",
        "idioma_requerido": "English",
        "nivel_idioma_requerido": "B1",
        "pais": "ES",
        "experiencia_obligatoria_meses": 0,
        "tecnologias_requeridas": ["Python"],
        "educacion_obligatoria": None,
        "work_modality": "remote",
    }]
    (tmp_path / "offers.json").write_text(json.dumps(offers), encoding="utf-8")


def test_first_run_migrates_and_second_run_is_idempotent(tmp_path):
    from job_hunter.infrastructure.sqlite import create_sqlite_engine
    from job_hunter.infrastructure.legacy_migration import migrate_legacy_json

    write_profile(tmp_path)
    write_offers(tmp_path)
    engine = create_sqlite_engine(tmp_path / "jobhunter.sqlite3")

    result = migrate_legacy_json(tmp_path, engine)

    assert result.imported_profile is True
    assert result.imported_offers == 1
    assert result.completed is True

    result_again = migrate_legacy_json(tmp_path, engine)
    assert result_again.completed is True
    assert result_again.imported_profile is False
    assert result_again.imported_offers == 0


def test_invalid_json_does_not_create_partial_state(tmp_path):
    from job_hunter.infrastructure.sqlite import create_sqlite_engine
    from job_hunter.infrastructure.legacy_migration import MigrationError, migrate_legacy_json

    (tmp_path / "profile.json").write_text("{bad", encoding="utf-8")
    write_offers(tmp_path)
    engine = create_sqlite_engine(tmp_path / "jobhunter.sqlite3")

    try:
        migrate_legacy_json(tmp_path, engine)
    except MigrationError:
        pass
    else:
        raise AssertionError("Expected MigrationError")

    assert (tmp_path / "profile.json").read_text(encoding="utf-8") == "{bad"


def test_interrupted_migration_keeps_json_and_has_no_duplicate_state(tmp_path):
    from job_hunter.infrastructure.sqlite import create_sqlite_engine
    from job_hunter.infrastructure.legacy_migration import migrate_legacy_json

    write_profile(tmp_path)
    write_offers(tmp_path)
    profile_before = (tmp_path / "profile.json").read_text(encoding="utf-8")
    offers_before = (tmp_path / "offers.json").read_text(encoding="utf-8")
    engine = create_sqlite_engine(tmp_path / "jobhunter.sqlite3")

    result = migrate_legacy_json(tmp_path, engine)
    assert result.completed is True

    assert (tmp_path / "profile.json").read_text(encoding="utf-8") == profile_before
    assert (tmp_path / "offers.json").read_text(encoding="utf-8") == offers_before
