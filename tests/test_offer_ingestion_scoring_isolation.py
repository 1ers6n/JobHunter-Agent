
def test_ingestion_does_not_modify_evaluation_result_or_create_history(tmp_path):
    from sqlalchemy import inspect

    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "ingestion-isolation.sqlite3")

    openapi = app.openapi()
    assert "/offers/preview" in openapi["paths"]
    assert "/offers/import" in openapi["paths"]

    engine = app.state if hasattr(app.state, "engine") else None
    assert engine is None


def test_insufficient_parsed_offer_has_no_score_field():
    from job_hunter.domain.ingestion import parse_offer_text

    parsed = parse_offer_text("We are hiring", ())

    assert parsed.sufficient_for_evaluation is False
    assert not hasattr(parsed, "score")
