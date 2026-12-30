import re

from fastapi.testclient import TestClient


def test_dashboard_evaluation_renders_breakdown_gaps_warnings_and_priority(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "dashboard-breakdown.sqlite3")

    with TestClient(app) as client:
        js = client.get("/static/app.js").text
        css = client.get("/static/styles.css").text

    assert "evaluation-breakdown" in js
    assert "breakdown-block" in js
    assert "extractBreakdownPoints" in js
    for label in ("Tecnologías", "Experiencia", "Idiomas", "Ubicación", "Formación"):
        assert label in js
    assert "result.reasons" in js
    assert "result.gaps" in js
    assert "result.warnings" in js
    assert "result.manual_review_priority" in js
    assert "Carencias" in js
    assert "Advertencias" in js
    assert "Revisión manual prioritaria" in js
    assert ".evaluation-breakdown" in css


def test_evaluation_api_provides_five_block_reasons_with_gaps_warnings_and_priority(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "dashboard-breakdown-api.sqlite3")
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
    }
    offer = {
        "id": "O3",
        "url": "https://example.com/jobs/3",
        "text": "Junior Python remote",
        "source": "manual",
        "idioma_requerido": "English",
        "nivel_idioma_requerido": "B1",
        "pais": None,
        "experiencia_obligatoria_meses": None,
        "tecnologias_requeridas": ["Python"],
        "educacion_obligatoria": None,
        "work_modality": "remote",
    }

    with TestClient(app) as client:
        client.put("/profile", json=profile)
        client.post("/offers", json=offer)
        evaluated = client.post("/offers/O3/evaluate")

    assert evaluated.status_code == 200
    result = evaluated.json()
    assert result["recommendation"] == "compatible"
    assert result["score"] == 85
    assert result["manual_review_priority"] is True
    assert result["gaps"]
    assert result["warnings"]
    expected_blocks = [
        ("Tecnologías", 40),
        ("Experiencia", 20),
        ("Idiomas", 20),
        ("Ubicación", 10),
        ("Formación", 10),
    ]
    assert len(result["reasons"]) == 5
    for reason, (label, maximum) in zip(result["reasons"], expected_blocks):
        match = re.match(rf"^{label} (\d+)/{maximum}(?::|$)", reason)
        assert match, reason
