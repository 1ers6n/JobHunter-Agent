from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import Column, Engine, MetaData, String, Table, select

from job_hunter.domain.offer import Offer
from job_hunter.domain.profile import Profile
from job_hunter.infrastructure.legacy_json import (
    LegacyJsonError,
    read_legacy_offers,
    read_legacy_profile,
)
from job_hunter.infrastructure.sqlalchemy_repositories import (
    SqlAlchemyOfferRepository,
    SqlAlchemyProfileRepository,
)


migration_metadata = MetaData()
migration_marker_table = Table(
    "migration_markers",
    migration_metadata,
    Column("name", String, primary_key=True),
    Column("completed_at", String, nullable=False),
)


class MigrationError(RuntimeError):
    pass


@dataclass(frozen=True, slots=True)
class MigrationResult:
    completed: bool
    imported_profile: bool
    imported_offers: int


def _datetime(value: str | None) -> datetime:
    if not value:
        return datetime(1970, 1, 1, tzinfo=timezone.utc)
    parsed = datetime.fromisoformat(value)
    return parsed if parsed.tzinfo is not None else parsed.replace(tzinfo=timezone.utc)


def _profile(data: dict) -> Profile:
    return Profile(
        country_of_residence=data.get("country_of_residence", ""),
        eligible_hiring_countries=tuple(data.get("eligible_hiring_countries", [])),
        work_modalities=tuple(data.get("work_modalities", [])),
        target_roles=tuple(data.get("target_roles", [])),
        target_seniority=tuple(data.get("target_seniority", [])),
        target_schedules=tuple(data.get("target_schedules", [])),
        education=tuple(data.get("education", [])),
        skills=tuple(
            item.get("name") if isinstance(item, dict) else str(item)
            for item in data.get("skills", [])
        ),
        languages=tuple(
            f'{item.get("language", "")}:{item.get("level", "")}'
            if isinstance(item, dict)
            else str(item)
            for item in data.get("languages", [])
        ),
        commercial_experience_months=data.get("commercial_experience_months", 0),
        projects=tuple(data.get("projects", [])),
        updated_at=_datetime(data.get("updated_at")),
    )


def _offer(data: dict) -> Offer:
    return Offer(
        id=str(data["id"]),
        url=str(data["url"]),
        text=str(data.get("text", "")),
        source=str(data.get("source", "manual")),
        captured_at=_datetime(data.get("captured_at")),
        idioma_requerido=data.get("idioma_requerido"),
        nivel_idioma_requerido=data.get("nivel_idioma_requerido"),
        pais=data.get("pais"),
        experiencia_obligatoria_meses=data.get("experiencia_obligatoria_meses"),
        tecnologias_requeridas=tuple(data.get("tecnologias_requeridas", [])),
        educacion_obligatoria=data.get("educacion_obligatoria"),
        work_modality=data.get("work_modality"),
    )


def migrate_legacy_json(data_dir: Path, engine: Engine) -> MigrationResult:
    migration_metadata.create_all(engine)

    with engine.connect() as connection:
        marker = connection.execute(
            select(migration_marker_table.c.name).where(
                migration_marker_table.c.name == "legacy-json"
            )
        ).first()
    if marker is not None:
        return MigrationResult(completed=True, imported_profile=False, imported_offers=0)

    try:
        profile_data = read_legacy_profile(data_dir / "profile.json")
        offer_data = read_legacy_offers(data_dir / "offers.json")

        profile_repository = SqlAlchemyProfileRepository(engine)
        offer_repository = SqlAlchemyOfferRepository(engine)

        imported_profile = False
        with engine.begin() as connection:
            if profile_data is not None:
                profile_repository.save(_profile(profile_data))
                imported_profile = True

            imported_offers = 0
            existing_urls = {offer.url for offer in offer_repository.list()}
            for item in offer_data:
                offer = _offer(item)
                if offer.url in existing_urls:
                    continue
                offer_repository.create(offer)
                existing_urls.add(offer.url)
                imported_offers += 1

            connection.execute(
                migration_marker_table.insert().values(
                    name="legacy-json",
                    completed_at=datetime.now(timezone.utc).isoformat(),
                )
            )

        return MigrationResult(
            completed=True,
            imported_profile=imported_profile,
            imported_offers=imported_offers,
        )
    except (LegacyJsonError, KeyError, TypeError, ValueError) as exc:
        raise MigrationError(str(exc)) from exc
