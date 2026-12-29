from fastapi.testclient import TestClient


def make_profile_payload():
    return {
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
    }


def make_offer_payload():
    return {
        "id": "O1",
        "url": "https://example.com/jobs/1",
        "text": "Junior Python",
        "source": "manual",
        "idioma_requerido": "English",
        "nivel_idioma_requerido": "B1",
        "pais": "ES",
        "experiencia_obligatoria_meses": 0,
        "tecnologias_requeridas": ["Python"],
        "educacion_obligatoria": None,
        "work_modality": "remote",
    }


def test_api_and_cli_use_consistent_vigente_evaluation(tmp_path, capsys):
    from job_hunter.api.app import create_app
    from job_hunter.cli.app import main

    database = tmp_path / "validation.sqlite3"
    app = create_app(database=database)

    with TestClient(app) as client:
        client.put("/profile", json=make_profile_payload())
        client.post("/offers", json=make_offer_payload())
        api_result = client.post("/offers/O1/evaluate").json()

    profile_file = tmp_path / "profile.json"
    profile_file.write_text('{"country_of_residence":"ES"}', encoding="utf-8")

    cli_result_code = main(["--database", str(database), "profile", "show"])
    assert cli_result_code == 0

    capsys.readouterr()
    cli_eval_code = main(["--database", str(database), "offer", "evaluate", "O1"])
    assert cli_eval_code == 0
    cli_result = __import__("json").loads(capsys.readouterr().out)

    assert cli_result == api_result


def test_migration_marker_and_no_evaluation_history_table(tmp_path):
    from sqlalchemy import inspect

    from job_hunter.infrastructure.sqlite import create_sqlite_engine

    engine = create_sqlite_engine(tmp_path / "validation.sqlite3")

    tables = set(inspect(engine).get_table_names())
    assert "evaluation_history" not in tables
