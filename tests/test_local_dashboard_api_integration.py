from fastapi.testclient import TestClient


def test_dashboard_full_flow_uses_real_endpoints_on_temporary_sqlite(tmp_path):
    from job_hunter.api.app import create_app

    database = tmp_path / "dashboard-integration.sqlite3"
    app = create_app(database=database)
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
    offer_text = "\n".join(
        [
            "Job Title: Junior Python Developer",
            "Company: Acme Robotics",
            "Work Modality: Remote",
            "Location: Spain",
            "Required: Python",
            "English B1 required",
            "Experience: 0 years",
            "No degree required",
        ]
    )

    with TestClient(app) as client:
        assert client.get("/").status_code == 200
        assert client.get("/static/styles.css").status_code == 200
        assert client.get("/static/app.js").status_code == 200
        assert client.get("/docs").status_code == 200
        assert client.get("/redoc").status_code == 200

        assert client.get("/profile").status_code == 404
        saved_profile = client.put("/profile", json=profile)
        assert saved_profile.status_code == 200
        assert client.get("/profile").json()["country_of_residence"] == "ES"

        preview = client.post(
            "/offers/preview",
            json={"text": offer_text, "url": "https://example.com/jobs/1"},
        )
        assert preview.status_code == 200
        assert preview.json()["persisted"] is False
        assert preview.json()["parsed"]["title"] == "Junior Python Developer"
        assert preview.json()["parsed"]["technologies"] == ["Python"]
        assert client.get("/offers").json() == []

        imported = client.post(
            "/offers/import",
            json={"text": offer_text, "url": "https://example.com/jobs/1"},
        )
        assert imported.status_code == 201
        assert imported.json()["persisted"] is True
        offer_id = imported.json()["offer"]["id"]
        duplicate = client.post(
            "/offers/import",
            json={"text": offer_text, "url": "https://example.com/jobs/1"},
        )
        assert duplicate.status_code == 201
        assert duplicate.json()["persisted"] is False
        assert duplicate.json()["offer"]["id"] == offer_id
        assert len(client.get("/offers").json()) == 1

        detail = client.get(f"/offers/{offer_id}")
        assert detail.status_code == 200
        assert detail.json()["text"] == offer_text
        assert detail.json()["work_modality"] == "remote"
        assert detail.json()["tecnologias_requeridas"] == ["Python"]

        evaluated = client.post(f"/offers/{offer_id}/evaluate")
        assert evaluated.status_code == 200
        result = evaluated.json()
        assert result["recommendation"] == "compatible"
        assert result["score"] == 100
        assert len(result["reasons"]) == 5
        assert len(client.get("/offers").json()) == 1

        removed = client.delete(f"/offers/{offer_id}")
        assert removed.status_code == 204
        assert client.get("/offers").json() == []
        assert client.get(f"/offers/{offer_id}").status_code == 404

    reopened = create_app(database=database)
    with TestClient(reopened) as client:
        assert client.get("/profile").status_code == 200
        assert client.get("/offers").json() == []


def test_dashboard_js_calls_every_existing_endpoint_in_the_flow(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "dashboard-integration-js.sqlite3")
    with TestClient(app) as client:
        js = client.get("/static/app.js").text

    for expected in (
        'fetch("/profile"',
        'method: "PUT"',
        'fetch("/offers/preview"',
        'fetch("/offers/import"',
        'fetch("/offers"',
        "/offers/${encodeURIComponent(offerId)}",
        "/evaluate",
        'method: "DELETE"',
    ):
        assert expected in js, expected
