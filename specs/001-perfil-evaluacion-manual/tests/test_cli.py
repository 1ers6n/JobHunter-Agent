"""Tests de la CLI minima (Spec 001, T5/T6/T10/T11)."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cli import main

PROFILE = {
    "country_of_residence": "ES",
    "eligible_hiring_countries": ["ES", "CO"],
    "work_modalities": ["remote"],
    "target_roles": ["Junior Python Developer"],
    "target_seniority": ["junior"],
    "target_schedules": ["full_time"],
    "education": [
        {
            "degree": "Ing eletrica",
            "institution": "Universidad",
            "status": "in_progress",
            "notes": None,
        }
    ],
    "skills": [{"name": "Python", "level": "intermediate", "category": "backend"}],
    "languages": [{"language": "English", "level": "B1"}],
    "commercial_experience_months": 0,
    "projects": [],
}


def write_profile_file(tmp_path: Path, data: dict) -> Path:
    path = tmp_path / "profile_input.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def run_cli(tmp_path: Path, *args: str):
    return main(["--data-dir", str(tmp_path), *args])


def test_profile_set_creates_and_updates(tmp_path, capsys):
    profile_file = write_profile_file(tmp_path, PROFILE)

    assert run_cli(tmp_path, "profile", "set", str(profile_file)) == 0
    saved = json.loads((tmp_path / "profile.json").read_text(encoding="utf-8"))
    assert saved["country_of_residence"] == "ES"
    assert saved["updated_at"]

    edited = dict(PROFILE, country_of_residence="CO")
    profile_file.write_text(json.dumps(edited), encoding="utf-8")
    assert run_cli(tmp_path, "profile", "set", str(profile_file)) == 0

    capsys.readouterr()
    assert run_cli(tmp_path, "profile", "show") == 0
    shown = json.loads(capsys.readouterr().out)
    assert shown["country_of_residence"] == "CO"


def test_profile_delete(tmp_path, capsys):
    profile_file = write_profile_file(tmp_path, PROFILE)
    assert run_cli(tmp_path, "profile", "set", str(profile_file)) == 0

    assert run_cli(tmp_path, "profile", "delete") == 0
    assert not (tmp_path / "profile.json").exists()
    assert run_cli(tmp_path, "profile", "show") == 1


def test_profile_set_rejects_invalid_json(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text("{not valid json", encoding="utf-8")
    assert run_cli(tmp_path, "profile", "set", str(bad)) == 2
    assert not (tmp_path / "profile.json").exists()


def test_offer_add_manual_and_duplicate(tmp_path, capsys):
    rc = run_cli(
        tmp_path,
        "offer",
        "add",
        "--url",
        "https://example.com/job/1",
        "--text",
        "Buscamos Junior Python Developer. Inglés B1.",
        "--idioma",
        "English",
        "--nivel-idioma",
        "B1",
        "--pais",
        "ES",
        "--experiencia-meses",
        "0",
        "--tecnologia",
        "Python",
    )
    assert rc == 0
    offers = json.loads((tmp_path / "offers.json").read_text(encoding="utf-8"))
    assert len(offers) == 1
    oferta = offers[0]
    assert oferta["source"] == "manual"
    assert oferta["url"] == "https://example.com/job/1"
    assert oferta["text"].startswith("Buscamos Junior Python Developer")
    assert oferta["captured_at"]
    assert oferta["idioma_requerido"] == "English"
    assert oferta["nivel_idioma_requerido"] == "B1"
    assert oferta["pais"] == "ES"
    assert oferta["experiencia_obligatoria_meses"] == 0
    assert oferta["tecnologias_requeridas"] == ["Python"]
    assert oferta["educacion_obligatoria"] is None

    capsys.readouterr()
    assert (
        run_cli(tmp_path, "offer", "add", "--url", "https://example.com/job/1", "--text", "Otra vez")
        == 0
    )
    offers = json.loads((tmp_path / "offers.json").read_text(encoding="utf-8"))
    assert len(offers) == 1


def test_offer_add_keeps_explicit_education_requirement(tmp_path, capsys):
    assert (
        run_cli(
            tmp_path,
            "offer",
            "add",
            "--url",
            "https://example.com/job/education",
            "--text",
            "Oferta con requisito educativo",
            "--educacion-obligatoria",
        )
        == 0
    )
    offers = json.loads((tmp_path / "offers.json").read_text(encoding="utf-8"))
    assert offers[0]["educacion_obligatoria"] is True


def test_offer_add_rejects_invalid_url_or_empty_text(tmp_path):
    assert run_cli(tmp_path, "offer", "add", "--url", "no-es-url", "--text", "Texto") == 2
    assert (
        run_cli(tmp_path, "offer", "add", "--url", "https://example.com/job/2", "--text", "   ")
        == 2
    )
    assert not (tmp_path / "offers.json").exists()


def test_offer_add_requires_text_or_text_file(tmp_path):
    assert run_cli(tmp_path, "offer", "add", "--url", "https://example.com/job/3") == 2


def test_offer_add_with_modalidad_remote(tmp_path, capsys):
    """T10: ofrecer --modalidad remote y guardarlo."""
    rc = run_cli(
        tmp_path,
        "offer",
        "add",
        "--url",
        "https://example.com/job/remote-1",
        "--text",
        "Oferta remota sin pais",
        "--idioma",
        "English",
        "--nivel-idioma",
        "B1",
        "--modalidad",
        "remote",
    )
    assert rc == 0
    offers = json.loads((tmp_path / "offers.json").read_text(encoding="utf-8"))
    assert offers[0]["work_modality"] == "remote"


def test_offer_add_with_modalidad_onsite(tmp_path, capsys):
    """T10: ofrecer --modalidad onsite y guardarlo."""
    rc = run_cli(
        tmp_path,
        "offer",
        "add",
        "--url",
        "https://example.com/job/onsite-1",
        "--text",
        "Oferta presencial",
        "--idioma",
        "English",
        "--nivel-idioma",
        "B1",
        "--pais",
        "ES",
        "--modalidad",
        "onsite",
    )
    assert rc == 0
    offers = json.loads((tmp_path / "offers.json").read_text(encoding="utf-8"))
    assert offers[0]["work_modality"] == "onsite"


def test_offer_add_with_modalidad_hybrid(tmp_path, capsys):
    """T10: ofrecer --modalidad hybrid y guardarlo."""
    rc = run_cli(
        tmp_path,
        "offer",
        "add",
        "--url",
        "https://example.com/job/hybrid-1",
        "--text",
        "Oferta hibrida",
        "--idioma",
        "English",
        "--nivel-idioma",
        "B1",
        "--pais",
        "ES",
        "--modalidad",
        "hybrid",
    )
    assert rc == 0
    offers = json.loads((tmp_path / "offers.json").read_text(encoding="utf-8"))
    assert offers[0]["work_modality"] == "hybrid"


def test_offer_evaluate_remote_sin_pais_manual_review(tmp_path, capsys):
    """T10: oferta remota sin pais -> compatible, manual_review_priority true."""
    profile_file = write_profile_file(tmp_path, PROFILE)
    assert run_cli(tmp_path, "profile", "set", str(profile_file)) == 0
    assert (
        run_cli(
            tmp_path,
            "offer",
            "add",
            "--url",
            "https://example.com/job/remote-2",
            "--text",
            "Oferta remota sin pais",
            "--idioma",
            "English",
            "--nivel-idioma",
            "B1",
            "--modalidad",
            "remote",
        )
        == 0
    )
    capsys.readouterr()
    assert run_cli(tmp_path, "offer", "evaluate", "https://example.com/job/remote-2") == 0
    result = json.loads(capsys.readouterr().out)
    assert result["recommendation"] == "compatible"
    assert result["incompatibility"] is None
    assert result["manual_review_priority"] == True


def test_offer_evaluate_sin_pais_no_remota_penalizacion(tmp_path, capsys):
    """T10: oferta sin pais y no remota -> manual_review_priority false."""
    profile_file = write_profile_file(tmp_path, PROFILE)
    assert run_cli(tmp_path, "profile", "set", str(profile_file)) == 0
    assert (
        run_cli(
            tmp_path,
            "offer",
            "add",
            "--url",
            "https://example.com/job/sin-pais",
            "--text",
            "Oferta sin pais y no remota",
            "--idioma",
            "English",
            "--nivel-idioma",
            "B1",
            "--experiencia-meses",
            "0",
            "--tecnologia",
            "Python",
        )
        == 0
    )
    capsys.readouterr()
    assert run_cli(tmp_path, "offer", "evaluate", "https://example.com/job/sin-pais") == 0
    result = json.loads(capsys.readouterr().out)
    assert result["recommendation"] == "compatible"
    assert result["manual_review_priority"] == False


def test_oferta_sin_datos_fundamentales_descartada_cli(tmp_path, capsys):
    """T11: oferta sin datos fundamentales -> descartada, score null."""
    profile_file = write_profile_file(tmp_path, PROFILE)
    assert run_cli(tmp_path, "profile", "set", str(profile_file)) == 0
    assert (
        run_cli(
            tmp_path,
            "offer",
            "add",
            "--url",
            "https://example.com/job/sin-datos",
            "--text",
            "Oferta sin datos",
        )
        == 0
    )
    capsys.readouterr()
    assert run_cli(tmp_path, "offer", "evaluate", "https://example.com/job/sin-datos") == 0
    result = json.loads(capsys.readouterr().out)
    assert result["recommendation"] == "descartada"
    assert result["score"] is None
    assert result["incompatibility"] == "Información insuficiente para evaluar"
    assert result["reasons"] == []
    assert result["gaps"] == []


def test_oferta_con_dos_datos_ausentes_advertencia_cli(tmp_path, capsys):
    """T11: oferta con 2 o mas datos fundamentales ausentes -> advertencia."""
    profile_file = write_profile_file(tmp_path, PROFILE)
    assert run_cli(tmp_path, "profile", "set", str(profile_file)) == 0
    assert (
        run_cli(
            tmp_path,
            "offer",
            "add",
            "--url",
            "https://example.com/job-dos-faltan",
            "--text",
            "Oferta sin tecnologias y sin pais",
            "--idioma",
            "English",
            "--nivel-idioma",
            "B1",
            "--experiencia-meses",
            "0",
        )
        == 0
    )
    capsys.readouterr()
    assert run_cli(tmp_path, "offer", "evaluate", "https://example.com/job-dos-faltan") == 0
    result = json.loads(capsys.readouterr().out)
    assert result["recommendation"] == "compatible"
    assert result["score"] is not None
    quality_warnings = [
        warning for warning in result["warnings"]
        if "Posible oferta de baja calidad o falsa" in warning
    ]
    assert len(quality_warnings) == 1


def test_oferta_remota_sin_pais_advertencia_cli(tmp_path, capsys):
    """T11: oferta remota sin pais -> advertencia con revision manual prioritaria."""
    profile_file = write_profile_file(tmp_path, PROFILE)
    assert run_cli(tmp_path, "profile", "set", str(profile_file)) == 0
    assert (
        run_cli(
            tmp_path,
            "offer",
            "add",
            "--url",
            "https://example.com/job-remota-sin-pais",
            "--text",
            "Oferta remota sin pais",
            "--idioma",
            "English",
            "--nivel-idioma",
            "B1",
            "--modalidad",
            "remote",
        )
        == 0
    )
    capsys.readouterr()
    assert run_cli(tmp_path, "offer", "evaluate", "https://example.com/job-remota-sin-pais") == 0
    result = json.loads(capsys.readouterr().out)
    assert result["recommendation"] == "compatible"
    assert result["manual_review_priority"] == True


def test_oferte_sin_datos_fundamentales_sin_perfil_fails(tmp_path, capsys):
    """Sin perfil guardado, evaluate falla."""
    assert (
        run_cli(
            tmp_path,
            "offer",
            "add",
            "--url",
            "https://example.com/job/sin-perfil-eval",
            "--text",
            "Oferta sin datos",
        )
        == 0
    )
    capsys.readouterr()
    assert run_cli(tmp_path, "offer", "evaluate", "https://example.com/job/sin-perfil-eval") == 1


def test_oferta_duplicada_no_duplica_con_modalidad(tmp_path, capsys):
    """URL duplicada con diferente modalidad no debe duplicarse."""
    profile_file = write_profile_file(tmp_path, PROFILE)
    assert run_cli(tmp_path, "profile", "set", str(profile_file)) == 0
    assert (
        run_cli(
            tmp_path,
            "offer",
            "add",
            "--url",
            "https://example.com/job/dup",
            "--text",
            "Primera oferta",
            "--idioma",
            "English",
            "--modalidad",
            "remote",
        )
        == 0
    )
    assert (
        run_cli(
            tmp_path,
            "offer",
            "add",
            "--url",
            "https://example.com/job/dup",
            "--text",
            "Segunda oferta",
            "--idioma",
            "English",
            "--modalidad",
            "onsite",
        )
        == 0
    )
    offers = json.loads((tmp_path / "offers.json").read_text(encoding="utf-8"))
    assert len(offers) == 1
    assert offers[0]["work_modality"] == "remote"  # Se devuelve la existente