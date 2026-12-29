from pathlib import Path
import tomllib

ROOT = Path(__file__).resolve().parents[1]


def test_pyproject_declares_project_and_dependencies():
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))

    project = pyproject["project"]
    assert project["requires-python"] == ">=3.13"

    dependencies = set(project["dependencies"])
    assert {"fastapi", "pydantic", "sqlalchemy"}.issubset(dependencies)


def test_package_layout_can_be_imported():
    import job_hunter

    assert job_hunter.__name__ == "job_hunter"
