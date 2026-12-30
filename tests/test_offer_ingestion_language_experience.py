
def test_extract_language_and_cefr_together():
    from job_hunter.domain.ingestion import extract_language_and_experience

    language, level, experience = extract_language_and_experience(
        "English C1 required\nExperience: 3 years"
    )

    assert language == "English"
    assert level == "C1"
    assert experience == 36


def test_extract_partial_language_components_without_inference():
    from job_hunter.domain.ingestion import extract_language_and_experience

    language, level, experience = extract_language_and_experience("English required")
    assert (language, level) == ("English", None)

    language, level, experience = extract_language_and_experience("C1 required")
    assert (language, level) == (None, "C1")


def test_extract_experience_in_months_and_without_explicit_data():
    from job_hunter.domain.ingestion import extract_language_and_experience

    _, _, experience = extract_language_and_experience("Experience: 18 months")
    assert experience == 18

    _, _, experience = extract_language_and_experience("We offer growth opportunities")
    assert experience is None
