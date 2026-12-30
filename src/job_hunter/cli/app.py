import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from job_hunter.domain.offer import Offer
from job_hunter.domain.profile import Profile
from job_hunter.infrastructure.sqlite import create_sqlite_engine
from job_hunter.infrastructure.sqlalchemy_repositories import (
    SqlAlchemyOfferRepository,
    SqlAlchemyProfileRepository,
)
from job_hunter.services.evaluation import (
    EvaluationService,
    ProfileRequiredError,
)
from job_hunter.services.ingestion import IngestionService


def _print_json(value) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2))


def _read_profile(path: Path) -> Profile:
    data = json.loads(path.read_text(encoding="utf-8"))
    education = tuple(data.get("education", []))
    projects = tuple(data.get("projects", []))
    skills = tuple(
        str(item.get("name", "")) if isinstance(item, dict) else str(item)
        for item in data.get("skills", [])
    )
    languages = tuple(
        f'{item.get("language", "")}:{item.get("level", "")}'
        if isinstance(item, dict)
        else str(item)
        for item in data.get("languages", [])
    )
    updated_at = data.get("updated_at")
    if updated_at:
        parsed = datetime.fromisoformat(updated_at)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
    else:
        parsed = datetime.now(timezone.utc)
    return Profile(
        country_of_residence=data["country_of_residence"],
        eligible_hiring_countries=tuple(data.get("eligible_hiring_countries", [])),
        work_modalities=tuple(data.get("work_modalities", [])),
        target_roles=tuple(data.get("target_roles", [])),
        target_seniority=tuple(data.get("target_seniority", [])),
        target_schedules=tuple(data.get("target_schedules", [])),
        education=education,
        skills=skills,
        languages=languages,
        commercial_experience_months=data.get("commercial_experience_months", 0),
        projects=projects,
        updated_at=parsed,
    )


def _profile_payload(profile: Profile) -> dict:
    return {
        "country_of_residence": profile.country_of_residence,
        "eligible_hiring_countries": list(profile.eligible_hiring_countries),
        "work_modalities": list(profile.work_modalities),
        "target_roles": list(profile.target_roles),
        "target_seniority": list(profile.target_seniority),
        "target_schedules": list(profile.target_schedules),
        "education": list(profile.education),
        "skills": list(profile.skills),
        "languages": list(profile.languages),
        "commercial_experience_months": profile.commercial_experience_months,
        "projects": list(profile.projects),
        "updated_at": profile.updated_at.isoformat(),
    }


def _offer_payload(offer: Offer) -> dict:
    return {
        "id": offer.id,
        "url": offer.url,
        "text": offer.text,
        "source": offer.source,
        "captured_at": offer.captured_at.isoformat(),
        "idioma_requerido": offer.idioma_requerido,
        "nivel_idioma_requerido": offer.nivel_idioma_requerido,
        "pais": offer.pais,
        "experiencia_obligatoria_meses": offer.experiencia_obligatoria_meses,
        "tecnologias_requeridas": list(offer.tecnologias_requeridas),
        "educacion_obligatoria": offer.educacion_obligatoria,
        "work_modality": offer.work_modality,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="jobhunter")
    parser.add_argument("--database", type=Path, required=True)
    subparsers = parser.add_subparsers(dest="command", required=True)

    profile = subparsers.add_parser("profile")
    profile_sub = profile.add_subparsers(dest="profile_command", required=True)
    profile_set = profile_sub.add_parser("set")
    profile_set.add_argument("file", type=Path)
    profile_sub.add_parser("show")

    offer = subparsers.add_parser("offer")
    offer_sub = offer.add_subparsers(dest="offer_command", required=True)

    offer_add = offer_sub.add_parser("add")
    offer_add.add_argument("--id", required=True)
    offer_add.add_argument("--url", required=True)
    offer_add.add_argument("--text", required=True)

    offer_sub.add_parser("list")

    offer_get = offer_sub.add_parser("get")
    offer_get.add_argument("offer_id")

    offer_update = offer_sub.add_parser("update")
    offer_update.add_argument("offer_id")
    offer_update.add_argument("--text", required=True)

    offer_delete = offer_sub.add_parser("delete")
    offer_delete.add_argument("offer_id")

    offer_evaluate = offer_sub.add_parser("evaluate")
    offer_evaluate.add_argument("offer_id")

    ingest_preview = offer_sub.add_parser("ingest-preview")
    ingest_preview.add_argument("--text")
    ingest_preview.add_argument("--text-file", type=Path)
    ingest_preview.add_argument("--url")

    ingest_save = offer_sub.add_parser("ingest-save")
    ingest_save.add_argument("--text")
    ingest_save.add_argument("--text-file", type=Path)
    ingest_save.add_argument("--url")

    return parser


def _resolve_ingestion_text(args) -> str | None:
    if args.text and args.text_file:
        print("Usa --text o --text-file, no ambos.", file=sys.stderr)
        return None
    if args.text:
        text = args.text
    elif args.text_file:
        try:
            text = args.text_file.read_text(encoding="utf-8")
        except OSError as exc:
            print(f"No se pudo leer el archivo de texto: {exc}", file=sys.stderr)
            return None
    else:
        print("Falta el texto (--text o --text-file).", file=sys.stderr)
        return None
    if not text.strip():
        print("El texto no puede estar vacío.", file=sys.stderr)
        return None
    return text


def _parsed_payload(parsed) -> dict:
    return {
        "title": parsed.title,
        "company": parsed.company,
        "work_modality": parsed.work_modality,
        "country": parsed.country,
        "salary_min": parsed.salary_min,
        "salary_max": parsed.salary_max,
        "salary_currency": parsed.salary_currency,
        "technologies": list(parsed.technologies),
        "language": parsed.language,
        "language_level": parsed.language_level,
        "experience_months": parsed.experience_months,
        "education_required": parsed.education_required,
        "unknown_fields": list(parsed.unknown_fields),
        "warnings": list(parsed.warnings),
        "source_text": parsed.source_text,
        "sufficient_for_evaluation": parsed.sufficient_for_evaluation,
    }


def main(argv: Optional[list[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    engine = create_sqlite_engine(args.database)
    profile_repository = SqlAlchemyProfileRepository(engine)
    offer_repository = SqlAlchemyOfferRepository(engine)

    if args.command == "profile":
        if args.profile_command == "set":
            profile = _read_profile(args.file)
            profile_repository.save(profile)
            print("Perfil guardado.")
            return 0
        profile = profile_repository.get()
        if profile is None:
            print("No hay perfil guardado.", file=sys.stderr)
            return 1
        _print_json(_profile_payload(profile))
        return 0

    if args.command == "offer":
        if args.offer_command == "add":
            offer = Offer(
                id=args.id,
                url=args.url,
                text=args.text,
                source="manual",
                captured_at=datetime.now(timezone.utc),
                idioma_requerido=None,
                nivel_idioma_requerido=None,
                pais=None,
                experiencia_obligatoria_meses=None,
                tecnologias_requeridas=(),
                educacion_obligatoria=None,
                work_modality=None,
            )
            offer_repository.create(offer)
            _print_json(_offer_payload(offer))
            return 0

        if args.offer_command == "list":
            _print_json([_offer_payload(offer) for offer in offer_repository.list()])
            return 0

        if args.offer_command == "get":
            offer = offer_repository.get(args.offer_id)
            if offer is None:
                print("Oferta no encontrada.", file=sys.stderr)
                return 1
            _print_json(_offer_payload(offer))
            return 0

        if args.offer_command == "update":
            offer = offer_repository.get(args.offer_id)
            if offer is None:
                print("Oferta no encontrada.", file=sys.stderr)
                return 1
            updated = Offer(
                id=offer.id,
                url=offer.url,
                text=args.text,
                source=offer.source,
                captured_at=offer.captured_at,
                idioma_requerido=offer.idioma_requerido,
                nivel_idioma_requerido=offer.nivel_idioma_requerido,
                pais=offer.pais,
                experiencia_obligatoria_meses=offer.experiencia_obligatoria_meses,
                tecnologias_requeridas=offer.tecnologias_requeridas,
                educacion_obligatoria=offer.educacion_obligatoria,
                work_modality=offer.work_modality,
            )
            _print_json(_offer_payload(offer_repository.update(updated)))
            return 0

        if args.offer_command == "delete":
            offer = offer_repository.get(args.offer_id)
            if offer is None:
                print("Oferta no encontrada.", file=sys.stderr)
                return 1
            offer_repository.delete(args.offer_id)
            print("Oferta eliminada.")
            return 0

        if args.offer_command in {"ingest-preview", "ingest-save"}:
            text = _resolve_ingestion_text(args)
            if text is None:
                return 1
            service = IngestionService(offer_repository)
            if args.offer_command == "ingest-preview":
                result = service.preview(text, args.url)
                _print_json({
                    "persisted": False,
                    "parsed": _parsed_payload(result.parsed),
                })
                return 0
            result = service.import_save(text, args.url)
            _print_json({
                "persisted": result.persisted,
                "offer": _offer_payload(result.offer),
            })
            return 0

        if args.offer_command == "evaluate":
            service = EvaluationService(profile_repository, offer_repository)
            try:
                result = service.evaluate_offer(args.offer_id)
            except ProfileRequiredError as exc:
                print(str(exc), file=sys.stderr)
                return 1
            except Exception as exc:
                print(str(exc), file=sys.stderr)
                return 1
            _print_json({
                "recommendation": result.recommendation,
                "incompatibility": result.incompatibility,
                "score": result.score,
                "reasons": list(result.reasons),
                "gaps": list(result.gaps),
                "manual_review_priority": result.manual_review_priority,
                "warnings": list(result.warnings),
            })
            return 0

    return 2
