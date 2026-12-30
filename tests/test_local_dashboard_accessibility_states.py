import re

from fastapi.testclient import TestClient


def test_dashboard_has_states_labels_aria_live_focus_and_safe_rendering(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "dashboard-a11y.sqlite3")

    with TestClient(app) as client:
        html = client.get("/").text
        js = client.get("/static/app.js").text
        css = client.get("/static/styles.css").text

    for state_text in (
        "Cargando perfil…",
        "Cargando ofertas…",
        "Sin ofertas. Importa una oferta para empezar.",
        "Preparando vista previa…",
        "Importando oferta…",
        "Evaluando oferta…",
        "Borrando oferta ${offerId}…",
    ):
        assert state_text in js, state_text
    assert "Error al cargar ofertas:" in js
    assert "Error al evaluar:" in js
    assert "Error al borrar:" in js

    assert "focus-visible" in css
    assert 'aria-live="polite"' in html
    assert html.count('aria-live="polite"') >= 6

    for element_id in re.findall(r'<(?:input|textarea)[^>]*\bid="([^"]+)"', html):
        assert f'for="{element_id}"' in html, element_id

    assert "innerHTML" not in js
    assert "insertAdjacentHTML" not in js
    assert "outerHTML" not in js
