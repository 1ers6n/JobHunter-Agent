from pathlib import Path


def test_default_local_directory_is_outside_repository(monkeypatch, tmp_path):
    from job_hunter.infrastructure.local_config import default_data_dir

    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "AppData" / "Local"))

    data_dir = default_data_dir()

    assert data_dir == tmp_path / "AppData" / "Local" / "JobHunterAgent"


def test_inside_repository_directory_is_rejected():
    from job_hunter.infrastructure.local_config import validate_data_dir

    repository_path = Path(__file__).resolve().parents[1]

    try:
        validate_data_dir(repository_path / "data")
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError")


def test_external_temp_directory_is_allowed(tmp_path):
    from job_hunter.infrastructure.local_config import validate_data_dir

    allowed = tmp_path / "outside-repository"

    assert validate_data_dir(allowed) == allowed


def test_api_bind_is_loopback_only():
    from job_hunter.api.app import LOCAL_BIND_HOST

    assert LOCAL_BIND_HOST == "127.0.0.1"
