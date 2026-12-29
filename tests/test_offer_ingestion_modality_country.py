
def test_extract_remote_modality_and_country_explicitly():
    from job_hunter.domain.ingestion import extract_modality_and_country

    modality, country = extract_modality_and_country(
        "Work Modality: Remote\nLocation: Spain"
    )

    assert modality == "remote"
    assert country == "ES"


def test_extract_hybrid_and_presential_modalities():
    from job_hunter.domain.ingestion import extract_modality_and_country

    assert extract_modality_and_country("Work Modality: Hybrid") == ("hybrid", None)
    assert extract_modality_and_country("Work Mode: Onsite") == ("onsite", None)


def test_unknown_modality_and_country_are_not_inferred():
    from job_hunter.domain.ingestion import extract_modality_and_country

    modality, country = extract_modality_and_country(
        "We are hiring a Junior Python Developer"
    )

    assert modality is None
    assert country is None


def test_country_codes_are_normalized_only_when_explicit():
    from job_hunter.domain.ingestion import extract_modality_and_country

    modality, country = extract_modality_and_country("Hiring Country: CO")

    assert modality is None
    assert country == "CO"
