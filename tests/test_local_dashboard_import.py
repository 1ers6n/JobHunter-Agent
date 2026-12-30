from fastapi.testclient import TestClient


def test_dashboard_import_requires_confirmation_and_shows_duplicate_state(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "dashboard-import.sqlite3")

    with TestClient(app) as client:
        html = client.get("/").text
        js = client.get("/static/app.js").text

    assert 'id="import-offer"' in html
    assert 'id="import-status"' in html
    assert "Confirmar importación" in html
    assert 'fetch("/offers/import"' in js
    assert 'readError(response, "No se pudo importar la oferta")' in js
    assert "result.persisted" in js
    assert "loadOffers()" in js
    assert 'addEventListener("click", importOffer)' in js


def test_import_api_returns_existing_offer_for_duplicate_url(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "dashboard-import-api.sqlite3")
    payload = {
        "text": "Job Title: Junior Python Developer\nRequired: Python",
        "url": "https://example.com/jobs/1",
    }

    with TestClient(app) as client:
        first = client.post("/offers/import", json=payload)
        second = client.post("/offers/import", json=payload)
        offers = client.get("/offers")
        invalid = client.post("/offers/import", json={"text": ""})

    assert first.status_code == 201
    assert first.json()["persisted"] is True
    assert second.status_code == 201
    assert second.json()["persisted"] is False
    assert second.json()["offer"]["id"] == first.json()["offer"]["id"]
    assert len(offers.json()) == 1
    assert invalid.status_code == 422
