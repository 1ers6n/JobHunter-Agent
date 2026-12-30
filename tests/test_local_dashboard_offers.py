from fastapi.testclient import TestClient


def test_dashboard_offers_list_detail_and_original_text_separation(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "dashboard-offers.sqlite3")

    with TestClient(app) as client:
        html = client.get("/").text
        js = client.get("/static/app.js").text

    assert 'id="offers-list"' in html
    assert 'id="offer-detail"' in html
    assert 'id="offers-status"' in html
    assert 'fetch("/offers"' in js
    assert "/offers/${encodeURIComponent(offerId)}" in js
    assert "renderOfferDetail" in js
    assert "Texto original" in js
    assert "Campos inferidos" in js
    assert "readError(response, \"No se pudo cargar la oferta\")" in js


def test_offer_list_and_detail_api_contract(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "dashboard-offers-api.sqlite3")

    with TestClient(app) as client:
        imported = client.post(
            "/offers/import",
            json={
                "text": "Job Title: Junior Python Developer\nWork modality: Remote\nCountry: ES\nRequired: Python",
                "url": "https://example.com/jobs/1",
            },
        )
        offer_id = imported.json()["offer"]["id"]
        listed = client.get("/offers")
        detail = client.get(f"/offers/{offer_id}")
        missing = client.get("/offers/O404")

    assert listed.status_code == 200
    assert len(listed.json()) == 1
    assert detail.status_code == 200
    assert detail.json()["id"] == offer_id
    assert "Junior Python Developer" in detail.json()["text"]
    assert detail.json()["work_modality"] == "remote"
    assert missing.status_code == 404
    assert missing.json()["detail"] == "Oferta no encontrada"
