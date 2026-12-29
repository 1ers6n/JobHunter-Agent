"""Tests unitarios para evaluator.py (Spec 001)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evaluator import (
    calcular_puntuacion,
    desglosar_puntuacion,
    detectar_incompatibilidad_excluyente,
)


def make_perfil(**overrides):
    base = {
        "country_of_residence": "ES",
        "eligible_hiring_countries": ["ES", "CO"],
        "work_modalities": ["remote"],
        "target_roles": [],
        "target_seniority": ["junior"],
        "target_schedules": ["full_time"],
        "education": [
            {
                "degree": "Ingeniería Electrónica",
                "institution": "Universidad",
                "status": "in_progress",
                "notes": None,
            }
        ],
        "skills": [
            {"name": "Python", "level": "intermediate", "category": "backend"},
            {"name": "Django", "level": "basic", "category": "backend"},
        ],
        "languages": [
            {"language": "English", "level": "B1"},
            {"language": "Spanish", "level": "native"},
        ],
        "commercial_experience_months": 0,
        "projects": [],
        "updated_at": None,
    }
    base.update(overrides)
    return base


def make_oferta(**overrides):
    """Oferta base con datos completos; los tests sobreescriben lo que quieran."""
    base = {
        "id": "O1",
        "url": "https://example.com/o1",
        "titulo": "Junior Developer",
        "descripcion": "Oferta de prueba",
        "idioma_requerido": "English",
        "nivel_idioma_requerido": "B1",
        "pais": "ES",
        "experiencia_obligatoria_meses": 0,
        "tecnologias_requeridas": ["Python"],
        "educacion_obligatoria": False,
        "type": "professional",
    }
    base.update(overrides)
    return base


# --- T2: detectar_incompatibilidad_excluyente ---


def test_sin_incompatibilidad():
    assert detectar_incompatibilidad_excluyente(make_oferta(), make_perfil()) is None


def test_incompatibilidad_idioma():
    oferta = make_oferta(idioma_requerido="English", nivel_idioma_requerido="C1")
    assert detectar_incompatibilidad_excluyente(oferta, make_perfil()) == "idioma"


def test_incompatibilidad_pais():
    oferta = make_oferta(pais="US")
    assert detectar_incompatibilidad_excluyente(oferta, make_perfil()) == "ubicación"


def test_incompatibilidad_experiencia():
    oferta = make_oferta(experiencia_obligatoria_meses=6)
    assert detectar_incompatibilidad_excluyente(oferta, make_perfil()) == "experiencia"


def test_pais_unknown_no_es_incompatibilidad():
    assert detectar_incompatibilidad_excluyente(make_oferta(pais="unknown"), make_perfil()) is None
    assert detectar_incompatibilidad_excluyente(make_oferta(pais="Worldwide"), make_perfil()) is None
    assert detectar_incompatibilidad_excluyente(make_oferta(pais=None), make_perfil()) is None


def test_idioma_sin_nivel_no_es_incompatibilidad():
    oferta = make_oferta(idioma_requerido="English", nivel_idioma_requerido=None)
    assert detectar_incompatibilidad_excluyente(oferta, make_perfil()) is None


# --- T3: calcular_puntuacion ---


def test_score_perfil_completo():
    oferta = make_oferta(
        idioma_requerido="English",
        nivel_idioma_requerido="B1",
        pais="ES",
        experiencia_obligatoria_meses=0,
        tecnologias_requeridas=["Python", "Django"],
    )
    assert calcular_puntuacion(oferta, make_perfil()) == 100


def test_score_tecnologia_faltante():
    oferta = make_oferta(tecnologias_requeridas=["Python", "Django", "SQL"])
    assert calcular_puntuacion(oferta, make_perfil()) == 90


def test_score_experiencia():
    oferta = make_oferta(experiencia_obligatoria_meses=6)
    assert calcular_puntuacion(oferta, make_perfil()) == 94


def test_score_idioma():
    oferta = make_oferta(idioma_requerido="English", nivel_idioma_requerido="C1")
    assert calcular_puntuacion(oferta, make_perfil()) == 80


def test_score_educacion_obligatoria():
    oferta = make_oferta(educacion_obligatoria=True)
    assert calcular_puntuacion(oferta, make_perfil()) == 90


def test_score_no_baja_de_cero():
    oferta = make_oferta(
        idioma_requerido="English",
        nivel_idioma_requerido="C2",
        pais="US",
        experiencia_obligatoria_meses=100,
        tecnologias_requeridas=["Rust", "Go", "Kotlin", "Swift", "Scala"],
        educacion_obligatoria=True,
    )
    assert calcular_puntuacion(oferta, make_perfil()) == 0


# --- T9: desglose de motivos y carencias (RF-04) ---


def test_desglose_puntuacion_completa():
    oferta = make_oferta(
        idioma_requerido="English",
        nivel_idioma_requerido="B1",
        pais="ES",
        experiencia_obligatoria_meses=0,
        tecnologias_requeridas=["Python", "Django"],
    )
    result = desglosar_puntuacion(oferta, make_perfil())
    assert result["score"] == 100
    assert result["reasons"] == [
        "Tecnologías 40/40: todas cubiertas (2/2).",
        "Experiencia 20/20: requiere 0 meses y el perfil acredita 0.",
        "Idiomas 20/20: requiere English B1; perfil B1.",
        "Ubicación 10/10: ES es elegible.",
        "Formación 10/10: no se exige formación completada.",
    ]
    assert result["gaps"] == []


def test_desglose_carenzas_y_puntos_por_bloque():
    oferta = make_oferta(
        idioma_requerido="English",
        nivel_idioma_requerido="C1",
        pais="ES",
        experiencia_obligatoria_meses=6,
        tecnologias_requeridas=["Python", "Django", "SQL"],
        educacion_obligatoria=True,
    )
    result = desglosar_puntuacion(oferta, make_perfil())
    assert result["score"] == 54
    assert result["score"] == calcular_puntuacion(oferta, make_perfil())
    assert result["reasons"] == [
        "Tecnologías 30/40: faltan SQL (2/3 cubiertas).",
        "Experiencia 14/20: requiere 6 meses y el perfil acredita 0 (faltan 6).",
        "Idiomas 0/20: requiere English C1 y el perfil no lo cubre.",
        "Ubicación 10/10: ES es elegible.",
        "Formación 0/10: se exige formación completada y el perfil no tiene ningún título completado.",
    ]
    assert result["gaps"] == [
        "Falta tecnología: SQL.",
        "Faltan 6 meses de experiencia comercial (0/6).",
        "Idioma: se requiere English C1 y el perfil tiene B1.",
        "Formación: se exige un título completado y el perfil no tiene ninguno.",
    ]


# --- T10: RF-07 (datos insuficientes para evaluar) ---


def test_oferta_sin_datos_fundamentales():
    oferta = make_oferta(
        tecnologias_requeridas=[],
        experiencia_obligatoria_meses=None,
        idioma_requerido=None,
        nivel_idioma_requerido=None,
        pais=None,
    )
    assert detectar_incompatibilidad_excluyente(oferta, make_perfil()) == "Información insuficiente para evaluar"
    result = desglosar_puntuacion(oferta, make_perfil())
    assert result["score"] is None
    assert result["reasons"] == []
    assert result["gaps"] == []


def test_oferta_sin_datos_fundamentales_remota():
    oferta = make_oferta(
        tecnologias_requeridas=[],
        experiencia_obligatoria_meses=None,
        idioma_requerido=None,
        nivel_idioma_requerido=None,
        pais=None,
        work_modality="remote",
    )
    assert detectar_incompatibilidad_excluyente(oferta, make_perfil()) == "Información insuficiente para evaluar"
    result = desglosar_puntuacion(oferta, make_perfil())
    assert result["score"] is None
    assert result["reasons"] == []
    assert result["gaps"] == []


def test_oferta_sin_datos_fundamentales_pais_worldwide():
    oferta = make_oferta(
        tecnologias_requeridas=[],
        experiencia_obligatoria_meses=None,
        idioma_requerido=None,
        nivel_idioma_requerido=None,
        pais="Worldwide",
    )
    assert detectar_incompatibilidad_excluyente(oferta, make_perfil()) == "Información insuficiente para evaluar"


def test_oferta_sin_datos_fundamentales_pais_unknown():
    oferta = make_oferta(
        tecnologias_requeridas=[],
        experiencia_obligatoria_meses=None,
        idioma_requerido=None,
        nivel_idioma_requerido=None,
        pais="unknown",
    )
    assert detectar_incompatibilidad_excluyente(oferta, make_perfil()) == "Información insuficiente para evaluar"


def test_oferta_sin_datos_fundamentales_pais_vacio():
    oferta = make_oferta(
        tecnologias_requeridas=[],
        experiencia_obligatoria_meses=None,
        idioma_requerido=None,
        nivel_idioma_requerido=None,
        pais="",
    )
    assert detectar_incompatibilidad_excluyente(oferta, make_perfil()) == "Información insuficiente para evaluar"


# --- T10: RF-08 (remota sin país, revisión prioritaria) ---


def test_desglose_remota_sin_pais_5_puntos():
    oferta = make_oferta(
        tecnologias_requeridas=["Python"],
        experiencia_obligatoria_meses=0,
        idioma_requerido="English",
        nivel_idioma_requerido="B1",
        pais=None,
        work_modality="remote",
    )
    result = desglosar_puntuacion(oferta, make_perfil())
    # 40 tech + 20 exp + 20 idioma + 5 ubicación + 10 edu = 95
    assert result["score"] == 95
    assert any("5/10" in r for r in result["reasons"])


# --- T10: RF-09 (sin país y no remota, penalización 0/10) ---


def test_desglose_sin_pais_no_remota_0_puntos():
    oferta = make_oferta(
        tecnologias_requeridas=["Python"],
        experiencia_obligatoria_meses=0,
        idioma_requerido="English",
        nivel_idioma_requerido="B1",
        pais=None,
        work_modality="onsite",
    )
    result = desglosar_puntuacion(oferta, make_perfil())
    # 40 tech + 20 exp + 20 idioma + 0 ubicación + 10 edu = 90
    assert result["score"] == 90
    assert any("0/10" in r and "país" in r.lower() for r in result["reasons"])


# --- T10: RF-10 (penalización campos unknown) ---


def test_desglose_unknown_tecnologias_20_40():
    oferta = make_oferta(tecnologias_requeridas=[])
    result = desglosar_puntuacion(oferta, make_perfil())
    # 20 tech + 20 exp + 20 idioma + 10 ubicación + 10 edu = 80
    assert result["score"] == 80
    assert any("20/40" in r for r in result["reasons"])


def test_desglose_unknown_experiencia_10_20():
    oferta = make_oferta(experiencia_obligatoria_meses=None)
    result = desglosar_puntuacion(oferta, make_perfil())
    # 40 tech + 10 exp + 20 idioma + 10 ubicación + 10 edu = 90
    assert result["score"] == 90
    assert any("10/20" in r for r in result["reasons"])


def test_desglose_unknown_idioma_10_20():
    oferta = make_oferta(idioma_requerido=None, nivel_idioma_requerido=None)
    result = desglosar_puntuacion(oferta, make_perfil())
    # 40 tech + 20 exp + 10 idioma + 10 ubicación + 10 edu = 90
    assert result["score"] == 90
    assert any("10/20" in r for r in result["reasons"])


# --- T10: RF-11 (advertencia de posible oferta de baja calidad o falsa) ---


def test_desglose_advertencia_multiples_ausentes():
    oferta = make_oferta(
        tecnologias_requeridas=[],
        experiencia_obligatoria_meses=None,
        idioma_requerido=None,
        nivel_idioma_requerido=None,
        pais="ES",
    )
    result = desglosar_puntuacion(oferta, make_perfil())
    assert len([a for a in result.get("warnings", []) if "baja calidad" in a or "falsa" in a]) >= 1
    assert result["score"] is not None  # 1 dato presente (país) → no es insuficiente
