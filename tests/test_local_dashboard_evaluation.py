from fastapi.testclient import TestClient


def test_dashboard_evaluation_uses_selected_offer_and_shows_result_without_history(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "dashboard-evaluation.sqlite3")

    with TestClient(app) as client:
        html = client.get("/").text
        js = client.get("/static/app.js").text

    assert 'id="evaluate-offer"' in html
    assert 'id="evaluation-result"' in html
    assert "Evaluar oferta seleccionada" in html
    assert "/evaluate" in js
    assert 'method: "POST"' in js
    assert 'readError(response, "No se pudo evaluar la oferta")' in js
    assert "renderEvaluation" in js
    assert "result.incompatibility" in js
    assert "result.score" in js
    assert "result.reasons" in js
    assert "localStorage" not in js


def test_evaluation_api_reports_missing_profile_and_does_not_create_history(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "dashboard-evaluation-api.sqlite3")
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

    with TestClient(app) as client:
        client.post("/offers", json=offer)
        without_profile = client.post("/offers/O1/evaluate")
        client.put("/profile", json=profile)
        compatible = client.post("/offers/O1/evaluate")
        offers_after = client.get("/offers")

        insufficient_offer = dict(offer, id="O2", tecnologias_requeridas=[], experiencia_obligatoria_meses=None, idioma_requerido=None, nivel_idioma_requerido=None, pais=None)
        client.post("/offers", json=insufficient_offer)
        insufficient = client.post("/offers/O2/evaluate")

    assert without_profile.status_code == 400
    assert without_profile.json()["detail"] == "No hay perfil vigente"
    assert compatible.status_code == 200
    assert compatible.json()["recommendation"] == "compatible"
    assert compatible.json()["score"] == 100
    assert compatible.json()["reasons"]
    assert len(offers_after.json()) == 1
    assert insufficient.status_code == 200
    assert insufficient.json()["recommendation"] == "descartada"
    assert insufficient.json()["score"] is None
    assert insufficient.json()["incompatibility"] == "Información insuficiente para evaluar"
