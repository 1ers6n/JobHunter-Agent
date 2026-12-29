from datetime import datetime, timezone

from job_hunter.domain.offer import Offer
from job_hunter.domain.profile import Profile


def make_profile(**overrides):
    base = {
        "country_of_residence": "ES",
        "eligible_hiring_countries": ("ES", "CO"),
        "work_modalities": ("remote",),
        "target_roles": ("junior",),
        "target_seniority": ("junior",),
        "target_schedules": ("full_time",),
        "education": (),
        "skills": ("Python",),
        "languages": ("English:B1",),
        "commercial_experience_months": 0,
        "projects": (),
        "updated_at": datetime(2026, 12, 29, tzinfo=timezone.utc),
    }
    base.update(overrides)
    return Profile(**base)


def make_offer(**overrides):
    base = {
        "id": "O1",
        "url": "https://example.com/o1",
        "text": "Junior Python",
        "source": "manual",
        "captured_at": datetime(2026, 12, 29, tzinfo=timezone.utc),
        "idioma_requerido": "English",
        "nivel_idioma_requerido": "B1",
        "pais": "ES",
        "experiencia_obligatoria_meses": 0,
        "tecnologias_requeridas": ("Python",),
        "educacion_obligatoria": False,
        "work_modality": "remote",
    }
    base.update(overrides)
    return Offer(**base)


def test_complete_offer_evaluates_as_compatible():
    from job_hunter.domain.evaluation import evaluate_offer

    result = evaluate_offer(make_offer(), make_profile())

    assert result.recommendation == "compatible"
    assert result.incompatibility is None
    assert result.score == 100
    assert result.manual_review_priority is False


def test_insufficient_offer_is_discarded_with_null_score():
    from job_hunter.domain.evaluation import evaluate_offer

    offer = make_offer(
        tecnologias_requeridas=(),
        experiencia_obligatoria_meses=None,
        idioma_requerido=None,
        nivel_idioma_requerido=None,
        pais=None,
    )

    result = evaluate_offer(offer, make_profile())

    assert result.recommendation == "descartada"
    assert result.incompatibility == "Información insuficiente para evaluar"
    assert result.score is None


def test_remote_offer_without_country_is_prioritized():
    from job_hunter.domain.evaluation import evaluate_offer

    offer = make_offer(pais=None, work_modality="remote")

    result = evaluate_offer(offer, make_profile())

    assert result.recommendation == "compatible"
    assert result.score == 95
    assert result.manual_review_priority is True


def test_evaluation_is_recalculated_without_history():
    from job_hunter.domain.evaluation import evaluate_offer

    offer = make_offer(pais=None, work_modality="remote")

    first = evaluate_offer(offer, make_profile())
    edited_profile = make_profile(country_of_residence="CO")
    second = evaluate_offer(offer, edited_profile)

    assert first.score == second.score == 95
    assert not hasattr(first, "history")
