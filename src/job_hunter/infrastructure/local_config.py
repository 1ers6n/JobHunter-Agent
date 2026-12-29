import os
from pathlib import Path


def default_data_dir() -> Path:
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        return Path(local_app_data) / "JobHunterAgent"
    return Path.home() / ".local" / "share" / "JobHunterAgent"


def validate_data_dir(path: Path) -> Path:
    candidate = path.expanduser().resolve()

    repository = Path(__file__).resolve().parents[3]
    try:
        candidate.relative_to(repository)
    except ValueError:
        return candidate

    raise ValueError("La ruta de datos no puede estar dentro del repositorio")
