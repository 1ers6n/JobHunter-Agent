from fastapi.testclient import TestClient


def test_dashboard_delete_requires_visible_confirmation_and_uses_selected_offer(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "dashboard-delete.sqlite3")

    with TestClient(app) as client:
        html = client.get("/").text
        js = client.get("/static/app.js").text

    assert 'id="request-delete-offer"' in html
    assert 'id="delete-confirm"' in html
    assert 'id="confirm-delete-offer"' in html
    assert 'id="cancel-delete-offer"' in html
    assert 'id="offer-action-status"' in html
    assert "DELETE" in js
    assert "selectedOfferId" in js
    assert 'readError(response, "No se pudo borrar la oferta")' in js
    assert 'addEventListener("click", requestDeleteOffer)' in js
    assert 'addEventListener("click", confirmDeleteOffer)' in js
    assert 'addEventListener("click", cancelDeleteOffer)' in js


def test_delete_api_removes_only_selected_offer(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "dashboard-delete-api.sqlite3")

    with TestClient(app) as client:
        first = client.post(
            "/offers/import",
            json={"text": "Job Title: Junior Python\nRequired: Python", "url": "https://example.com/jobs/1"},
        )
        second = client.post(
            "/offers/import",
            json={"text": "Job Title: Junior Django\nRequired: Django", "url": "https://example.com/jobs/2"},
        )
        removed = client.delete(f"/offers/{first.json()['offer']['id']}")
        remaining = client.get("/offers")
        missing = client.delete(f"/offers/{first.json()['offer']['id']}")

    assert removed.status_code == 204
    assert [offer["id"] for offer in remaining.json()] == [second.json()["offer"]["id"]]
    assert missing.status_code == 404
    assert missing.json()["detail"] == "Oferta no encontrada"
