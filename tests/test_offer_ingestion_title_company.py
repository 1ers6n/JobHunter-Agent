def test_extract_title_and_company_from_explicit_labels():
    from job_hunter.domain.ingestion import extract_title_and_company

    title, company = extract_title_and_company(
        "Job Title: Junior Python Developer\nCompany: Acme Robotics"
    )

    assert title == "Junior Python Developer"
    assert company == "Acme Robotics"


def test_extract_title_and_company_returns_none_when_not_explicit():
    from job_hunter.domain.ingestion import extract_title_and_company

    title, company = extract_title_and_company("We are hiring for a developer role")

    assert title is None
    assert company is None


def test_extract_title_only_and_company_only_independently():
    from job_hunter.domain.ingestion import extract_title_and_company

    title, company = extract_title_and_company("Position: Backend Engineer")
    assert title == "Backend Engineer"
    assert company is None

    title, company = extract_title_and_company("Employer: Northwind")
    assert title is None
    assert company == "Northwind"
