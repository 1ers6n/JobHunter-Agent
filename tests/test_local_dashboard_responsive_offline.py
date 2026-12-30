import re
from pathlib import Path

from fastapi.testclient import TestClient


def test_dashboard_is_offline_responsive_and_has_documented_verification(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "dashboard-responsive.sqlite3")

    with TestClient(app) as client:
        html = client.get("/").text
        css = client.get("/static/styles.css").text
        js = client.get("/static/app.js").text

    assert 'name="viewport"' in html
    assert re.search(r'<link[^>]+href="/static/styles\.css"', html)
    assert re.search(r'<script[^>]+src="/static/app\.js"', html)
    assert not re.search(r'<(?:link|script)[^>]+(?:href|src)="https?://', html, re.IGNORECASE)
    assert "@import" not in css
    assert "http://" not in css.lower()
    assert "https://" not in css.lower()
    assert "url(" not in css.lower()
    assert "http://" not in js.lower()
    assert "https://" not in js.lower()
    assert "@media (max-width: 375px)" in css
    assert "grid-template-columns: 1fr" in css
    assert "focus-visible" in css

    verification = Path(__file__).resolve().parents[1] / "specs" / "004-local-dashboard" / "verification.md"
    assert verification.exists()
    text = verification.read_text(encoding="utf-8")
    for expected in ("375 px", "Edge", "Sin overflow horizontal", "Foco de teclado"):
        assert expected in text
