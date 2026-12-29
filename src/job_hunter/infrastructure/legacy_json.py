import json
from pathlib import Path
from typing import Any


class LegacyJsonError(ValueError):
    pass


def _read_json(path: Path) -> Any:
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise LegacyJsonError(f"JSON inválido en {path.name}: {exc.msg}") from exc
    except OSError as exc:
        raise LegacyJsonError(f"No se pudo leer {path.name}: {exc}") from exc


def read_legacy_profile(path: Path) -> dict[str, Any] | None:
    value = _read_json(path)
    if value is None:
        return None
    if not isinstance(value, dict):
        raise LegacyJsonError(f"El perfil en {path.name} debe ser un objeto JSON")
    return value


def read_legacy_offers(path: Path) -> list[dict[str, Any]]:
    value = _read_json(path)
    if value is None:
        return []
    if not isinstance(value, list):
        raise LegacyJsonError(f"Las ofertas en {path.name} deben ser una lista JSON")
    if not all(isinstance(item, dict) for item in value):
        raise LegacyJsonError(f"Todas las ofertas en {path.name} deben ser objetos JSON")
    return value
