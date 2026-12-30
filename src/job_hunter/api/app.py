from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, HttpUrl

from job_hunter.domain.offer import Offer
from job_hunter.domain.profile import Profile
from job_hunter.infrastructure.sqlite import create_sqlite_engine
from job_hunter.infrastructure.sqlalchemy_repositories import (
    SqlAlchemyOfferRepository,
    SqlAlchemyProfileRepository,
)
from job_hunter.services.evaluation import (
    EvaluationService,
    OfferRequiredError,
    ProfileRequiredError,
)
from job_hunter.services.ingestion import IngestionService

LOCAL_BIND_HOST = "127.0.0.1"


class ProfilePayload(BaseModel):
    country_of_residence: str
    eligible_hiring_countries: list[str]
    work_modalities: list[str]
    target_roles: list[str]
    target_seniority: list[str]
    target_schedules: list[str]
    education: list[dict]
    skills: list[dict]
    languages: list[dict]
    commercial_experience_months: int = Field(ge=0)
    projects: list[dict]


class OfferPayload(BaseModel):
    id: Optional[str] = None
    url: HttpUrl
    text: str = Field(min_length=1)
    source: str = "manual"
    idioma_requerido: Optional[str] = None
    nivel_idioma_requerido: Optional[str] = None
    pais: Optional[str] = None
    experiencia_obligatoria_meses: Optional[int] = Field(default=None, ge=0)
    tecnologias_requeridas: list[str] = Field(default_factory=list)
    educacion_obligatoria: Optional[bool] = None
    work_modality: Optional[str] = None


class EvaluationResponse(BaseModel):
    recommendation: str
    incompatibility: Optional[str] = None
    score: Optional[int] = None
    reasons: list[str]
    gaps: list[str]
    manual_review_priority: bool
    warnings: list[str]


class IngestionRequest(BaseModel):
    text: str = Field(min_length=1)
    url: Optional[str] = None


def _profile(payload: ProfilePayload) -> Profile:
    return Profile(
        country_of_residence=payload.country_of_residence,
        eligible_hiring_countries=tuple(payload.eligible_hiring_countries),
        work_modalities=tuple(payload.work_modalities),
        target_roles=tuple(payload.target_roles),
        target_seniority=tuple(payload.target_seniority),
        target_schedules=tuple(payload.target_schedules),
        education=tuple(payload.education),
        skills=tuple(
            str(item.get("name", "")) if isinstance(item, dict) else str(item)
            for item in payload.skills
        ),
        languages=tuple(
            f'{item.get("language", "")}:{item.get("level", "")}'
            if isinstance(item, dict)
            else str(item)
            for item in payload.languages
        ),
        commercial_experience_months=payload.commercial_experience_months,
        projects=tuple(payload.projects),
        updated_at=datetime.now(timezone.utc),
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


def _offer(payload: OfferPayload, offer_id: str) -> Offer:
    return Offer(
        id=offer_id,
        url=str(payload.url),
        text=payload.text,
        source=payload.source,
        captured_at=datetime.now(timezone.utc),
        idioma_requerido=payload.idioma_requerido,
        nivel_idioma_requerido=payload.nivel_idioma_requerido,
        pais=payload.pais,
        experiencia_obligatoria_meses=payload.experiencia_obligatoria_meses,
        tecnologias_requeridas=tuple(payload.tecnologias_requeridas),
        educacion_obligatoria=payload.educacion_obligatoria,
        work_modality=payload.work_modality,
    )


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


def create_app(database: str | Path) -> FastAPI:
    engine = create_sqlite_engine(database)
    profile_repository = SqlAlchemyProfileRepository(engine)
    offer_repository = SqlAlchemyOfferRepository(engine)

    app = FastAPI(title="JobHunter Agent", docs_url="/docs", redoc_url="/redoc")

    static_dir = Path(__file__).resolve().parent / "static"
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

    @app.get("/")
    def dashboard():
        return FileResponse(static_dir / "index.html", media_type="text/html")

    @app.put("/profile")
    def save_profile(payload: ProfilePayload):
        return _profile_payload(profile_repository.save(_profile(payload)))

    @app.get("/profile")
    def get_profile():
        profile = profile_repository.get()
        if profile is None:
            raise HTTPException(status_code=404, detail="No hay perfil guardado")
        return _profile_payload(profile)

    @app.delete("/profile", status_code=204)
    def delete_profile():
        profile_repository.delete()

    @app.post("/offers", status_code=201)
    def create_offer(payload: OfferPayload):
        offer_id = payload.id or f"O{len(offer_repository.list()) + 1}"
        return _offer_payload(offer_repository.create(_offer(payload, offer_id)))

    @app.get("/offers")
    def list_offers():
        return [_offer_payload(offer) for offer in offer_repository.list()]

    @app.get("/offers/{offer_id}")
    def get_offer(offer_id: str):
        offer = offer_repository.get(offer_id)
        if offer is None:
            raise HTTPException(status_code=404, detail="Oferta no encontrada")
        return _offer_payload(offer)

    @app.put("/offers/{offer_id}")
    def update_offer(offer_id: str, payload: OfferPayload):
        current = offer_repository.get(offer_id)
        if current is None:
            raise HTTPException(status_code=404, detail="Oferta no encontrada")
        updated = _offer(payload, offer_id)
        updated = type(updated)(
            id=current.id,
            url=current.url,
            text=updated.text,
            source=current.source,
            captured_at=current.captured_at,
            idioma_requerido=updated.idioma_requerido,
            nivel_idioma_requerido=updated.nivel_idioma_requerido,
            pais=updated.pais,
            experiencia_obligatoria_meses=updated.experiencia_obligatoria_meses,
            tecnologias_requeridas=updated.tecnologias_requeridas,
            educacion_obligatoria=updated.educacion_obligatoria,
            work_modality=updated.work_modality,
        )
        return _offer_payload(offer_repository.update(updated))

    @app.delete("/offers/{offer_id}", status_code=204)
    def delete_offer(offer_id: str):
        offer = offer_repository.get(offer_id)
        if offer is None:
            raise HTTPException(status_code=404, detail="Oferta no encontrada")
        offer_repository.delete(offer_id)

    ingestion_service = IngestionService(offer_repository)

    @app.post("/offers/preview")
    def preview_offer(payload: IngestionRequest):
        result = ingestion_service.preview(payload.text, payload.url)
        parsed = result.parsed
        return {
            "persisted": False,
            "parsed": {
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
            },
        }

    @app.post("/offers/import", status_code=201)
    def import_offer(payload: IngestionRequest):
        result = ingestion_service.import_save(payload.text, payload.url)
        return {
            "persisted": result.persisted,
            "offer": _offer_payload(result.offer),
        }

    evaluation_service = EvaluationService(profile_repository, offer_repository)

    @app.post("/offers/{offer_id}/evaluate", response_model=EvaluationResponse)
    def evaluate_offer(offer_id: str):
        try:
            result = evaluation_service.evaluate_offer(offer_id)
        except ProfileRequiredError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except OfferRequiredError as exc:
            raise HTTPException(status_code=404, detail="Oferta no encontrada") from exc
        return {
            "recommendation": result.recommendation,
            "incompatibility": result.incompatibility,
            "score": result.score,
            "reasons": list(result.reasons),
            "gaps": list(result.gaps),
            "manual_review_priority": result.manual_review_priority,
            "warnings": list(result.warnings),
        }

    app.state.host = LOCAL_BIND_HOST
    app.state.port = 8000
    return app
