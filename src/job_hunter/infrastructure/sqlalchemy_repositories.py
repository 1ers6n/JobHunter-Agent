import json
from datetime import datetime, timezone

from sqlalchemy import Column, Engine, ForeignKey, Integer, MetaData, String, Table, Text, Boolean, select

from job_hunter.domain.offer import Offer
from job_hunter.domain.profile import Profile


metadata = MetaData()

profile_table = Table(
    "profiles",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("country_of_residence", String, nullable=False),
    Column("eligible_hiring_countries", Text, nullable=False),
    Column("work_modalities", Text, nullable=False),
    Column("target_roles", Text, nullable=False),
    Column("target_seniority", Text, nullable=False),
    Column("target_schedules", Text, nullable=False),
    Column("education", Text, nullable=False),
    Column("skills", Text, nullable=False),
    Column("languages", Text, nullable=False),
    Column("commercial_experience_months", Integer, nullable=False),
    Column("projects", Text, nullable=False),
    Column("updated_at", String, nullable=False),
)

offer_table = Table(
    "offers",
    metadata,
    Column("id", String, primary_key=True),
    Column("url", String, nullable=False),
    Column("text", Text, nullable=False),
    Column("source", String, nullable=False),
    Column("captured_at", String, nullable=False),
    Column("idioma_requerido", String, nullable=True),
    Column("nivel_idioma_requerido", String, nullable=True),
    Column("pais", String, nullable=True),
    Column("experiencia_obligatoria_meses", Integer, nullable=True),
    Column("tecnologias_requeridas", Text, nullable=False),
    Column("educacion_obligatoria", Boolean, nullable=True),
    Column("work_modality", String, nullable=True),
)


def _tuple_json(value):
    return json.dumps(list(value), ensure_ascii=False)


def _tuple_from_json(value: str) -> tuple:
    return tuple(json.loads(value))


def _datetime_from_iso(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    return parsed if parsed.tzinfo is not None else parsed.replace(tzinfo=timezone.utc)


class SqlAlchemyProfileRepository:
    def __init__(self, engine: Engine) -> None:
        self.engine = engine
        metadata.create_all(engine)

    def get(self) -> Profile | None:
        with self.engine.connect() as connection:
            row = connection.execute(select(profile_table).limit(1)).mappings().first()
        if row is None:
            return None
        return Profile(
            country_of_residence=row["country_of_residence"],
            eligible_hiring_countries=_tuple_from_json(row["eligible_hiring_countries"]),
            work_modalities=_tuple_from_json(row["work_modalities"]),
            target_roles=_tuple_from_json(row["target_roles"]),
            target_seniority=_tuple_from_json(row["target_seniority"]),
            target_schedules=_tuple_from_json(row["target_schedules"]),
            education=tuple(json.loads(row["education"])),
            skills=_tuple_from_json(row["skills"]),
            languages=_tuple_from_json(row["languages"]),
            commercial_experience_months=row["commercial_experience_months"],
            projects=tuple(json.loads(row["projects"])),
            updated_at=_datetime_from_iso(row["updated_at"]),
        )

    def save(self, profile: Profile) -> Profile:
        with self.engine.begin() as connection:
            connection.execute(profile_table.delete())
            connection.execute(
                profile_table.insert().values(
                    id=1,
                    country_of_residence=profile.country_of_residence,
                    eligible_hiring_countries=_tuple_json(profile.eligible_hiring_countries),
                    work_modalities=_tuple_json(profile.work_modalities),
                    target_roles=_tuple_json(profile.target_roles),
                    target_seniority=_tuple_json(profile.target_seniority),
                    target_schedules=_tuple_json(profile.target_schedules),
                    education=json.dumps(profile.education, ensure_ascii=False),
                    skills=_tuple_json(profile.skills),
                    languages=_tuple_json(profile.languages),
                    commercial_experience_months=profile.commercial_experience_months,
                    projects=json.dumps(profile.projects, ensure_ascii=False),
                    updated_at=profile.updated_at.isoformat(),
                )
            )
        return profile

    def delete(self) -> None:
        with self.engine.begin() as connection:
            connection.execute(profile_table.delete())


class SqlAlchemyOfferRepository:
    def __init__(self, engine: Engine) -> None:
        self.engine = engine
        metadata.create_all(engine)

    def create(self, offer: Offer) -> Offer:
        with self.engine.begin() as connection:
            connection.execute(
                offer_table.insert().values(
                    id=offer.id,
                    url=offer.url,
                    text=offer.text,
                    source=offer.source,
                    captured_at=offer.captured_at.isoformat(),
                    idioma_requerido=offer.idioma_requerido,
                    nivel_idioma_requerido=offer.nivel_idioma_requerido,
                    pais=offer.pais,
                    experiencia_obligatoria_meses=offer.experiencia_obligatoria_meses,
                    tecnologias_requeridas=_tuple_json(offer.tecnologias_requeridas),
                    educacion_obligatoria=offer.educacion_obligatoria,
                    work_modality=offer.work_modality,
                )
            )
        return offer

    def list(self) -> tuple[Offer, ...]:
        with self.engine.connect() as connection:
            rows = connection.execute(select(offer_table)).mappings().all()
        return tuple(self._to_offer(row) for row in rows)

    def get(self, offer_id: str) -> Offer | None:
        with self.engine.connect() as connection:
            row = connection.execute(
                select(offer_table).where(offer_table.c.id == offer_id)
            ).mappings().first()
        return None if row is None else self._to_offer(row)

    def update(self, offer: Offer) -> Offer:
        with self.engine.begin() as connection:
            connection.execute(
                offer_table.update()
                .where(offer_table.c.id == offer.id)
                .values(
                    url=offer.url,
                    text=offer.text,
                    source=offer.source,
                    captured_at=offer.captured_at.isoformat(),
                    idioma_requerido=offer.idioma_requerido,
                    nivel_idioma_requerido=offer.nivel_idioma_requerido,
                    pais=offer.pais,
                    experiencia_obligatoria_meses=offer.experiencia_obligatoria_meses,
                    tecnologias_requeridas=_tuple_json(offer.tecnologias_requeridas),
                    educacion_obligatoria=offer.educacion_obligatoria,
                    work_modality=offer.work_modality,
                )
            )
        return offer

    def delete(self, offer_id: str) -> None:
        with self.engine.begin() as connection:
            connection.execute(offer_table.delete().where(offer_table.c.id == offer_id))

    def _to_offer(self, row) -> Offer:
        return Offer(
            id=row["id"],
            url=row["url"],
            text=row["text"],
            source=row["source"],
            captured_at=_datetime_from_iso(row["captured_at"]),
            idioma_requerido=row["idioma_requerido"],
            nivel_idioma_requerido=row["nivel_idioma_requerido"],
            pais=row["pais"],
            experiencia_obligatoria_meses=row["experiencia_obligatoria_meses"],
            tecnologias_requeridas=_tuple_from_json(row["tecnologias_requeridas"]),
            educacion_obligatoria=row["educacion_obligatoria"],
            work_modality=row["work_modality"],
        )
