"""CLI mínima para la Spec 001 (perfil y captura manual de ofertas)."""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional
from urllib.parse import urlparse

from evaluator import evaluar_oferta

_UNKNOWN_VALUES = {"", "unknown", "worldwide", "none", "null"}
_CEFR_LEVELS = {"a1", "a2", "b1", "b2", "c1", "c2", "native"}

PROFILE_REQUIRED_FIELDS = (
    "country_of_residence",
    "eligible_hiring_countries",
    "work_modalities",
    "target_roles",
    "target_seniority",
    "target_schedules",
    "education",
    "skills",
    "languages",
    "commercial_experience_months",
    "projects",
)
PROFILE_LIST_FIELDS = (
    "eligible_hiring_countries",
    "work_modalities",
    "target_roles",
    "target_seniority",
    "target_schedules",
    "education",
    "skills",
    "languages",
    "projects",
)


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _default_data_dir() -> Path:
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        return Path(local_app_data) / "JobHunterAgent"
    return Path.home() / ".local" / "share" / "JobHunterAgent"


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def _error(message: str) -> None:
    print(message, file=sys.stderr)


def _print_json(data: Any) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))


def _normalize_country(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    clean = value.strip()
    if clean.lower() in _UNKNOWN_VALUES:
        return None
    return clean.upper()


def _normalize_language_level(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    clean = value.strip()
    if clean.lower() in _UNKNOWN_VALUES:
        return None
    return "native" if clean.lower() == "native" else clean.upper()


def _is_known(value: Any) -> bool:
    if value is None:
        return False
    return str(value).strip().lower() not in _UNKNOWN_VALUES


def _is_known_country(value: Any) -> bool:
    return _is_known(value)


def _validate_profile(profile: Any) -> Optional[str]:
    if not isinstance(profile, dict):
        return "El perfil debe ser un objeto JSON."
    missing = [field for field in PROFILE_REQUIRED_FIELDS if field not in profile]
    if missing:
        return f"Faltan campos obligatorios en el perfil: {', '.join(missing)}."
    for field in PROFILE_LIST_FIELDS:
        if not isinstance(profile[field], list):
            return f"El campo '{field}' debe ser una lista."
    months = profile["commercial_experience_months"]
    if isinstance(months, bool) or not isinstance(months, int) or months < 0:
        return "El campo 'commercial_experience_months' debe ser un entero >= 0."
    return None


def _is_valid_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def _profile_path(data_dir: Path) -> Path:
    return data_dir / "profile.json"


def _offers_path(data_dir: Path) -> Path:
    return data_dir / "offers.json"


def load_profile(data_dir: Path) -> Optional[dict[str, Any]]:
    path = _profile_path(data_dir)
    if not path.exists():
        return None
    return _read_json(path)


def load_offers(data_dir: Path) -> list[dict[str, Any]]:
    path = _offers_path(data_dir)
    if not path.exists():
        return []
    return _read_json(path)


def _cmd_profile_set(data_dir: Path, file_arg: Optional[str]) -> int:
    try:
        if file_arg is None or file_arg == "-":
            raw = sys.stdin.read()
        else:
            raw = Path(file_arg).read_text(encoding="utf-8")
        profile = json.loads(raw)
    except (OSError, json.JSONDecodeError) as exc:
        _error(f"No se pudo leer el perfil: {exc}")
        return 2

    validation_error = _validate_profile(profile)
    if validation_error:
        _error(validation_error)
        return 2

    profile["updated_at"] = _now_iso()
    _write_json(_profile_path(data_dir), profile)
    print("Perfil guardado.")
    return 0


def _cmd_profile_show(data_dir: Path) -> int:
    try:
        profile = load_profile(data_dir)
    except (OSError, json.JSONDecodeError) as exc:
        _error(f"No se pudo leer el perfil: {exc}")
        return 1
    if profile is None:
        _error("No hay perfil guardado.")
        return 1
    _print_json(profile)
    return 0


def _cmd_profile_delete(data_dir: Path) -> int:
    path = _profile_path(data_dir)
    if path.exists():
        path.unlink()
    print("Perfil eliminado.")
    return 0


def _resolve_offer_text(args: argparse.Namespace) -> Optional[str]:
    if args.text is not None and args.text_file is not None:
        _error("Usa --text o --text-file, no ambos.")
        return None
    if args.text is not None:
        text = args.text
    elif args.text_file is not None:
        try:
            text = Path(args.text_file).read_text(encoding="utf-8")
        except OSError as exc:
            _error(f"No se pudo leer el archivo de texto: {exc}")
            return None
    else:
        _error("Falta el texto de la oferta (--text o --text-file).")
        return None
    if not text.strip():
        _error("El texto de la oferta no puede estar vacío.")
        return None
    return text.strip()


def _cmd_offer_add(data_dir: Path, args: argparse.Namespace) -> int:
    url = args.url.strip()
    if not _is_valid_url(url):
        _error("URL inválida: debe usar http o https y tener host.")
        return 2

    text = _resolve_offer_text(args)
    if text is None:
        return 2

    if args.experiencia_meses is not None and args.experiencia_meses < 0:
        _error("--experiencia-meses debe ser un entero >= 0.")
        return 2

    offers = load_offers(data_dir)
    for existing in offers:
        if existing.get("url") == url:
            _error("Ya existe una oferta con esa URL; se devuelve la existente.")
            _print_json(existing)
            return 0

    offer = {
        "id": f"O{len(offers) + 1}",
        "url": url,
        "text": text,
        "source": "manual",
        "captured_at": _now_iso(),
        "idioma_requerido": (args.idioma.strip() if args.idioma else None),
        "nivel_idioma_requerido": _normalize_language_level(args.nivel_idioma),
        "pais": _normalize_country(args.pais),
        "experiencia_obligatoria_meses": args.experiencia_meses,
        "tecnologias_requeridas": [t.strip() for t in args.tecnologia if t.strip()],
        "educacion_obligatoria": args.educacion_obligatoria,
        "work_modality": args.modalidad,
    }
    offers.append(offer)
    _write_json(_offers_path(data_dir), offers)
    _print_json(offer)
    return 0


def _evaluation_warnings(offer: dict[str, Any]) -> list[str]:
    warnings: list[str] = []
    if not _is_known_country(offer.get("pais")):
        warnings.append("País no especificado o 'Worldwide'; revisión manual.")
    nivel = str(offer.get("nivel_idioma_requerido") or "").strip().lower()
    if not _is_known(offer.get("idioma_requerido")) or nivel not in _CEFR_LEVELS:
        warnings.append("Nivel de idioma no especificado; revisión manual.")
    return warnings


def _cmd_offer_evaluate(data_dir: Path, target: str) -> int:
    try:
        profile = load_profile(data_dir)
        offers = load_offers(data_dir)
    except (OSError, json.JSONDecodeError) as exc:
        _error(f"No se pudieron leer los datos: {exc}")
        return 1

    if profile is None:
        _error("No hay perfil guardado; crea uno antes de evaluar.")
        return 1

    offer = next(
        (o for o in offers if o.get("id") == target or o.get("url") == target), None
    )
    if offer is None:
        _error(f"No se encontró la oferta: {target}")
        return 1

    result = evaluar_oferta(offer, profile)

    _print_json(
        {
            "offer_id": offer.get("id"),
            "url": offer.get("url"),
            "recommendation": result["recommendation"],
            "incompatibility": result["incompatibility"],
            "score": result["score"],
            "reasons": result["reasons"],
            "gaps": result["gaps"],
            "manual_review_priority": result["manual_review_priority"],
            "warnings": result["warnings"],
        }
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="jobhunter", description="JobHunter Agent — CLI mínima (Spec 001)"
    )
    parser.add_argument("--data-dir", type=Path, default=None)
    subparsers = parser.add_subparsers(dest="command", required=True)

    profile_parser = subparsers.add_parser("profile", help="Gestión del perfil profesional")
    profile_sub = profile_parser.add_subparsers(dest="profile_command", required=True)

    profile_set = profile_sub.add_parser("set", help="Crea o actualiza el perfil desde JSON")
    profile_set.add_argument("file", nargs="?", help="Archivo JSON; si se omite, lee stdin")
    profile_sub.add_parser("show", help="Muestra el perfil guardado")
    profile_sub.add_parser("delete", help="Elimina el perfil guardado")

    offer_parser = subparsers.add_parser("offer", help="Captura y evaluación de ofertas")
    offer_sub = offer_parser.add_subparsers(dest="offer_command", required=True)

    offer_add = offer_sub.add_parser("add", help="Captura manual de una oferta")
    offer_add.add_argument("--url", required=True)
    offer_add.add_argument("--text")
    offer_add.add_argument("--text-file", type=Path)
    offer_add.add_argument("--idioma")
    offer_add.add_argument("--nivel-idioma")
    offer_add.add_argument("--pais")
    offer_add.add_argument("--experiencia-meses", type=int)
    offer_add.add_argument("--tecnologia", action="append", default=[])
    offer_add.add_argument("--educacion-obligatoria", action="store_true", default=None)
    offer_add.add_argument("--modalidad", choices=["remote", "hybrid", "onsite"], default=None)

    offer_eval = offer_sub.add_parser("evaluate", help="Evalúa una oferta por id o URL")
    offer_eval.add_argument("target")

    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    data_dir = args.data_dir if args.data_dir is not None else _default_data_dir()

    if args.command == "profile":
        if args.profile_command == "set":
            return _cmd_profile_set(data_dir, args.file)
        if args.profile_command == "show":
            return _cmd_profile_show(data_dir)
        if args.profile_command == "delete":
            return _cmd_profile_delete(data_dir)
    elif args.command == "offer":
        if args.offer_command == "add":
            return _cmd_offer_add(data_dir, args)
        if args.offer_command == "evaluate":
            return _cmd_offer_evaluate(data_dir, args.target)

    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
