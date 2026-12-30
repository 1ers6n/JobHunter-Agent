from fastapi.testclient import TestClient


def test_dashboard_preview_uses_existing_endpoint_and_renders_unknown_warnings(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "dashboard-preview.sqlite3")

    with TestClient(app) as client:
        html = client.get("/").text
        js = client.get("/static/app.js").text

    assert 'id="offer-url"' in html
    assert 'id="offer-text"' in html
    assert 'id="preview-offer"' in html
    assert 'id="preview-result"' in html
    assert 'fetch("/offers/preview"' in js
    assert '"/offers/parse"' not in js
    assert "unknown_fields" in js
    assert "warnings" in js
    assert "readError(response" in js
    assert "response.status" in js
    assert "persisted" in js
    assert "El texto de la oferta no puede estar vacío." in js


def test_preview_api_returns_unknowns_without_persisting(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "dashboard-preview-api.sqlite3")

    with TestClient(app) as client:
        preview = client.post(
            "/offers/preview",
            json={"text": "Junior developer", "url": "https://example.com/jobs/1"},
        )
        offers = client.get("/offers")
        invalid = client.post("/offers/preview", json={"text": ""})

    assert preview.status_code == 200
    payload = preview.json()
    assert payload["persisted"] is False
    assert payload["parsed"]["unknown_fields"]
    assert payload["parsed"]["warnings"]
    assert offers.json() == []
    assert invalid.status_code == 422
