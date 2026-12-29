from datetime import datetime, timezone

from job_hunter.domain.profile import Profile


def make_profile(**overrides):
    data = {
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
    data.update(overrides)
    return Profile(**data)


class FakeProfileRepository:
    def __init__(self):
        self.profile = None

    def get(self):
        return self.profile

    def save(self, profile):
        self.profile = profile
        return profile

    def delete(self):
        self.profile = None


def test_create_update_and_get_profile():
    from job_hunter.services.profile import ProfileService

    repository = FakeProfileRepository()
    service = ProfileService(repository)

    created = service.save_profile(make_profile())
    updated = service.save_profile(make_profile(country_of_residence="CO"))

    assert created.country_of_residence == "ES"
    assert updated.country_of_residence == "CO"
    assert service.get_profile().country_of_residence == "CO"


def test_profile_is_absent_when_not_saved():
    from job_hunter.services.profile import ProfileService

    service = ProfileService(FakeProfileRepository())

    assert service.get_profile() is None


def test_delete_profile_does_not_remove_offers():
    from job_hunter.services.profile import ProfileService

    repository = FakeProfileRepository()
    repository.save(make_profile())
    service = ProfileService(repository)

    deleted = service.delete_profile()

    assert deleted is None
    assert service.get_profile() is None
