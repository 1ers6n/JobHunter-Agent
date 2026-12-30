from fastapi.testclient import TestClient


def test_preview_endpoint_does_not_persist(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "ingestion-preview.sqlite3")

    with TestClient(app) as client:
        response = client.post(
            "/offers/preview",
            json={"text": "Job Title: Junior Python Developer\nRequired: Python"},
        )

    assert response.status_code == 200
    assert response.json()["persisted"] is False
    assert response.json()["parsed"]["title"] == "Junior Python Developer"


def test_import_endpoint_persists_one_offer(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "ingestion-import.sqlite3")

    with TestClient(app) as client:
        response = client.post(
            "/offers/import",
            json={
                "text": "Job Title: Junior Python Developer\nRequired: Python",
                "url": "https://example.com/jobs/1",
            },
        )
        offers = client.get("/offers")

    assert response.status_code == 201
    assert response.json()["persisted"] is True
    assert len(offers.json()) == 1
