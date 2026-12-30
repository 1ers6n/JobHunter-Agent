
def test_education_required_explicitly_true():
    from job_hunter.domain.ingestion import extract_education_and_sufficiency

    education, sufficient = extract_education_and_sufficiency(
        "Bachelor degree required",
        technologies=("Python",),
        experience_months=None,
        language="English",
        country="ES",
    )

    assert education is True
    assert sufficient is True


def test_education_explicitly_not_required_is_false():
    from job_hunter.domain.ingestion import extract_education_and_sufficiency

    education, sufficient = extract_education_and_sufficiency(
        "No degree required",
        technologies=(),
        experience_months=12,
        language=None,
        country=None,
    )

    assert education is False
    assert sufficient is True


def test_absent_education_and_four_fundamental_fields_unknown_is_insufficient():
    from job_hunter.domain.ingestion import extract_education_and_sufficiency

    education, sufficient = extract_education_and_sufficiency(
        "We are looking for an exceptional person",
        technologies=(),
        experience_months=None,
        language=None,
        country=None,
    )

    assert education is None
    assert sufficient is False
