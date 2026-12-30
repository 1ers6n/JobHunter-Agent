
def test_extract_known_technologies_from_fixed_catalog():
    from job_hunter.domain.ingestion import extract_technologies

    catalog = (
        ("python", ("Python",)),
        ("django", ("Django",)),
        ("postgresql", ("PostgreSQL", "Postgres")),
    )

    result = extract_technologies(
        "Required: Python, Django and PostgreSQL",
        catalog,
    )

    assert result == ("Python", "Django", "PostgreSQL")


def test_extract_aliases_and_deduplicate_known_technology():
    from job_hunter.domain.ingestion import extract_technologies

    catalog = (("postgresql", ("PostgreSQL", "Postgres")),)

    result = extract_technologies("Postgres + PostgreSQL database", catalog)

    assert result == ("PostgreSQL",)


def test_unknown_technologies_return_empty_tuple():
    from job_hunter.domain.ingestion import extract_technologies

    catalog = (("python", ("Python",)),)

    assert extract_technologies("We use Rust and Go", catalog) == ()
