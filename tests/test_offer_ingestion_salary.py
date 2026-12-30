
def test_extract_complete_salary_range_and_currency():
    from job_hunter.domain.ingestion import extract_salary

    assert extract_salary("Salary: EUR 40,000 - 55,000 per year") == (
        40000,
        55000,
        "EUR",
    )


def test_extract_partial_salary_values():
    from job_hunter.domain.ingestion import extract_salary

    assert extract_salary("Salary: Up to €60k per year") == (None, 60000, "EUR")
    assert extract_salary("Salary: From $80k") == (80000, None, "USD")


def test_salary_without_currency_or_currency_without_amount_is_unknown():
    from job_hunter.domain.ingestion import extract_salary

    assert extract_salary("Salary: 50,000 - 60,000") == (None, None, None)
    assert extract_salary("Salary: EUR per year") == (None, None, None)


def test_salary_is_not_converted_or_period_inferred():
    from job_hunter.domain.ingestion import extract_salary

    assert extract_salary("Salary: 30k - 40k USD") == (30000, 40000, "USD")
