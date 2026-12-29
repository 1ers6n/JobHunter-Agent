from datetime import datetime, timezone

from fastapi.testclient import TestClient


def make_profile_payload(**overrides):
    data = {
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
    data.update(overrides)
    return data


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


def test_api_profile_and_offer_crud(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "api.sqlite3")

    with TestClient(app) as client:
        created_profile = client.put("/profile", json=make_profile_payload())
        assert created_profile.status_code == 200

        shown_profile = client.get("/profile")
        assert shown_profile.status_code == 200
        assert shown_profile.json()["country_of_residence"] == "ES"

        created_offer = client.post("/offers", json=make_offer_payload())
        assert created_offer.status_code == 201

        listed = client.get("/offers")
        assert listed.status_code == 200
        assert len(listed.json()) == 1

        updated = client.put("/offers/O1", json=make_offer_payload(text="Junior Python Developer"))
        assert updated.status_code == 200
        assert updated.json()["source"] == "manual"
        assert updated.json()["url"] == "https://example.com/jobs/1"

        deleted = client.delete("/offers/O1")
        assert deleted.status_code == 204
        assert client.get("/offers").json() == []

        deleted_profile = client.delete("/profile")
        assert deleted_profile.status_code == 204
        assert client.get("/profile").status_code == 404


def test_swagger_docs_available(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "api-docs.sqlite3")

    with TestClient(app) as client:
        response = client.get("/docs")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_api_rejects_invalid_offer(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "api-invalid.sqlite3")

    with TestClient(app) as client:
        response = client.post("/offers", json={"url": "not-a-url", "text": ""})

    assert response.status_code == 422
