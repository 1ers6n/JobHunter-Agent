from fastapi.testclient import TestClient


def test_dashboard_profile_form_contains_get_and_put_flow(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "dashboard-profile.sqlite3")

    with TestClient(app) as client:
        html = client.get("/").text
        js = client.get("/static/app.js").text

    assert 'id="profile-form"' in html
    assert 'id="save-profile"' in html
    for field_id in (
        "profile-country",
        "profile-eligible-countries",
        "profile-modalities",
        "profile-roles",
        "profile-seniority",
        "profile-schedules",
        "profile-experience",
        "profile-skills",
        "profile-languages",
        "profile-education",
        "profile-projects",
    ):
        assert f'id="{field_id}"' in html
    assert 'fetch("/profile"' in js
    assert 'method: "PUT"' in js
    assert 'addEventListener("submit", saveProfile)' in js
    assert ".reset()" not in js


def test_dashboard_profile_put_and_get_remain_operational(tmp_path):
    from job_hunter.api.app import create_app

    app = create_app(database=tmp_path / "dashboard-profile-api.sqlite3")
    profile = {
        "country_of_residence": "ES",
        "eligible_hiring_countries": ["ES", "CO"],
        "work_modalities": ["remote"],
        "target_roles": ["junior"],
        "target_seniority": ["junior"],
        "target_schedules": ["full_time"],
        "education": [],
        "skills": [{"name": "Python", "level": "intermediate", "category": "backend"}],
        "languages": [{"language": "English", "level": "B1"}],
        "commercial_experience_months": 0,
        "projects": [],
    }

    with TestClient(app) as client:
        saved = client.put("/profile", json=profile)
        loaded = client.get("/profile")

    assert saved.status_code == 200
    assert loaded.status_code == 200
    assert loaded.json()["country_of_residence"] == "ES"
