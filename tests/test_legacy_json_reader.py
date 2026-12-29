import json


def test_reads_valid_profile_and_offers_without_modifying_files(tmp_path):
    from job_hunter.infrastructure.legacy_json import read_legacy_profile, read_legacy_offers

    profile_path = tmp_path / "profile.json"
    offers_path = tmp_path / "offers.json"
    profile_path.write_text(json.dumps({"country_of_residence": "ES"}), encoding="utf-8")
    offers_path.write_text(json.dumps([{"id": "O1", "url": "https://example.com/1"}]), encoding="utf-8")

    profile_before = profile_path.read_text(encoding="utf-8")
    offers_before = offers_path.read_text(encoding="utf-8")

    assert read_legacy_profile(profile_path) == {"country_of_residence": "ES"}
    assert read_legacy_offers(offers_path) == [{"id": "O1", "url": "https://example.com/1"}]
    assert profile_path.read_text(encoding="utf-8") == profile_before
    assert offers_path.read_text(encoding="utf-8") == offers_before


def test_missing_files_return_empty_values(tmp_path):
    from job_hunter.infrastructure.legacy_json import read_legacy_profile, read_legacy_offers

    assert read_legacy_profile(tmp_path / "profile.json") is None
    assert read_legacy_offers(tmp_path / "offers.json") == []


def test_invalid_json_is_reported_without_partial_import(tmp_path):
    from job_hunter.infrastructure.legacy_json import LegacyJsonError, read_legacy_profile

    invalid = tmp_path / "profile.json"
    invalid.write_text("{bad json", encoding="utf-8")

    try:
        read_legacy_profile(invalid)
    except LegacyJsonError:
        pass
    else:
        raise AssertionError("Expected LegacyJsonError")

    assert invalid.read_text(encoding="utf-8") == "{bad json"
