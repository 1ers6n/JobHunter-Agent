from fastapi.testclient import TestClient


def make_profile_payload(country="ES"):
    return {
        "country_of_residence": country,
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


def make_offer_payload(**overrides):
    data = {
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
    data.update(overrides)
    return data


def test_evaluation_without_profile_returns_error(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "api-eval-no-profile.sqlite3")

    with TestClient(app) as client:
        client.post("/offers", json=make_offer_payload())
        response = client.post("/offers/O1/evaluate")

    assert response.status_code == 400
    assert "perfil" in response.json()["detail"].lower()


def test_evaluation_returns_vigente_result_and_recalculates(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "api-eval.sqlite3")

    with TestClient(app) as client:
        client.put("/profile", json=make_profile_payload())
        client.post("/offers", json=make_offer_payload())

        compatible = client.post("/offers/O1/evaluate")
        assert compatible.status_code == 200
        assert compatible.json()["recommendation"] == "compatible"
        assert compatible.json()["score"] == 100

        client.put("/profile", json=make_profile_payload(country="CO"))
        recalculated = client.post("/offers/O1/evaluate")
        assert recalculated.status_code == 200
        assert recalculated.json()["score"] == 100


def test_evaluation_discards_insufficient_offer(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "api-eval-insufficient.sqlite3")

    with TestClient(app) as client:
        client.put("/profile", json=make_profile_payload())
        client.post("/offers", json=make_offer_payload(
            tecnologias_requeridas=[],
            experiencia_obligatoria_meses=None,
            idioma_requerido=None,
            nivel_idioma_requerido=None,
            pais=None,
        ))

        response = client.post("/offers/O1/evaluate")

    assert response.status_code == 200
    assert response.json()["recommendation"] == "descartada"
    assert response.json()["score"] is None


def test_evaluation_openapi_declares_200_response_properties(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "api-eval-openapi.sqlite3")

    openapi = app.openapi()
    operation = openapi["paths"]["/offers/{offer_id}/evaluate"]["post"]
    response = operation["responses"]["200"]
    schema = response["content"]["application/json"]["schema"]

    if "$ref" in schema:
        schema_name = schema["$ref"].rsplit("/", 1)[-1]
        properties = openapi["components"]["schemas"][schema_name]["properties"]
    else:
        properties = schema["properties"]

    assert set(properties) == {
        "recommendation",
        "incompatibility",
        "score",
        "reasons",
        "gaps",
        "manual_review_priority",
        "warnings",
    }
