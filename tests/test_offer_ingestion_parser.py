
def test_parse_complete_offer_deterministically():
    from job_hunter.domain.ingestion import parse_offer_text

    catalog = (
        ("python", ("Python",)),
        ("django", ("Django",)),
    )
    text = """Job Title: Junior Python Developer
Company: Acme Robotics
Work Modality: Remote
Location: Spain
Salary: EUR 40,000 - 55,000 per year
Required: Python and Django
English C1 required
Experience: 3 years
Bachelor degree required"""

    first = parse_offer_text(text, catalog)
    second = parse_offer_text(text, catalog)

    assert first == second
    assert first.title == "Junior Python Developer"
    assert first.company == "Acme Robotics"
    assert first.work_modality == "remote"
    assert first.country == "ES"
    assert first.salary_currency == "EUR"
    assert first.technologies == ("Python", "Django")
    assert first.language == "English"
    assert first.language_level == "C1"
    assert first.experience_months == 36
    assert first.education_required is True
    assert first.sufficient_for_evaluation is True


def test_parse_partial_offer_marks_unknowns_and_warning():
    from job_hunter.domain.ingestion import parse_offer_text

    result = parse_offer_text("We are hiring for a software role", ())

    assert result.title is None
    assert result.company is None
    assert result.work_modality is None
    assert result.country is None
    assert result.technologies == ()
    assert result.sufficient_for_evaluation is False
    assert result.unknown_fields
    assert result.warnings
