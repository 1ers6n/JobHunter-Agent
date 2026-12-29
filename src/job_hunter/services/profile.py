from job_hunter.domain.profile import Profile
from job_hunter.ports.repositories import ProfileRepository


class ProfileService:
    def __init__(self, repository: ProfileRepository) -> None:
        self._repository = repository

    def save_profile(self, profile: Profile) -> Profile:
        return self._repository.save(profile)

    def get_profile(self) -> Profile | None:
        return self._repository.get()

    def delete_profile(self) -> None:
        self._repository.delete()
