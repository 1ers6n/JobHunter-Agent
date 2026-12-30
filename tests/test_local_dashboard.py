from fastapi.testclient import TestClient


def test_dashboard_root_and_static_assets_are_local(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "dashboard.sqlite3")

    with TestClient(app) as client:
        root = client.get("/")
        css = client.get("/static/styles.css")
        js = client.get("/static/app.js")
        docs = client.get("/docs")
        redoc = client.get("/redoc")

    assert root.status_code == 200
    assert "text/html" in root.headers["content-type"]
    assert css.status_code == 200
    assert js.status_code == 200
    assert docs.status_code == 200
    assert redoc.status_code == 200


def test_dashboard_assets_do_not_reference_remote_urls(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "dashboard-assets.sqlite3")

    with TestClient(app) as client:
        css = client.get("/static/styles.css").text
        js = client.get("/static/app.js").text

    assert "http://" not in css.lower()
    assert "https://" not in css.lower()
    assert "http://" not in js.lower()
    assert "https://" not in js.lower()
