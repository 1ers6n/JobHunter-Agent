def test_parsed_offer_preview_and_import_contracts_are_pure():
    from dataclasses import replace

    from job_hunter.domain.ingestion import ParsedOffer, PreviewResult

    parsed = ParsedOffer(
        title=None,
        company=None,
        work_modality=None,
        country=None,
        salary_min=None,
        salary_max=None,
        salary_currency=None,
        technologies=(),
        language=None,
        language_level=None,
        experience_months=None,
        education_required=None,
        unknown_fields=("title", "company"),
        warnings=("No se encontró título explícito.",),
        source_text="Junior developer",
        sufficient_for_evaluation=False,
    )
    preview = PreviewResult(parsed=parsed, persisted=False)

    changed = replace(parsed, title="Junior Developer")

    assert parsed.title is None
    assert changed.title == "Junior Developer"
    assert preview.persisted is False
    assert preview.parsed is parsed
