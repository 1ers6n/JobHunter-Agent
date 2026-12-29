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
    path = tmp_path / "profile-input.json"
    path.write_text(json.dumps(profile), encoding="utf-8")
    return path


def test_cli_profile_offer_crud_and_evaluation(tmp_path, capsys):
    from job_hunter.cli.app import main

    profile_file = write_profile(tmp_path)
    database = tmp_path / "cli.sqlite3"

    assert main(["--database", str(database), "profile", "set", str(profile_file)]) == 0

    capsys.readouterr()
    assert main(["--database", str(database), "profile", "show"]) == 0
    profile = json.loads(capsys.readouterr().out)
    assert profile["country_of_residence"] == "ES"

    assert main([
        "--database", str(database), "offer", "add",
        "--id", "O1",
        "--url", "https://example.com/jobs/1",
        "--text", "Junior Python",
    ]) == 0

    capsys.readouterr()
    assert main(["--database", str(database), "offer", "list"]) == 0
    offers = json.loads(capsys.readouterr().out)
    assert len(offers) == 1

    assert main([
        "--database", str(database), "offer", "update", "O1",
        "--text", "Junior Python Developer",
    ]) == 0

    capsys.readouterr()
    assert main(["--database", str(database), "offer", "evaluate", "O1"]) == 0
    evaluation = json.loads(capsys.readouterr().out)
    assert evaluation["recommendation"] in {"compatible", "descartada"}

    assert main(["--database", str(database), "offer", "delete", "O1"]) == 0

    capsys.readouterr()
    assert main(["--database", str(database), "offer", "list"]) == 0
    assert json.loads(capsys.readouterr().out) == []


def test_cli_returns_error_when_profile_is_missing(tmp_path, capsys):
    from job_hunter.cli.app import main

    database = tmp_path / "cli-empty.sqlite3"

    assert main(["--database", str(database), "offer", "add", "--id", "O1", "--url", "https://example.com/1", "--text", "Test"]) == 0

    capsys.readouterr()
    assert main(["--database", str(database), "offer", "evaluate", "O1"]) == 1
