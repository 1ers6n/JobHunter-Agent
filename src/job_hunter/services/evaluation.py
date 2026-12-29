from job_hunter.domain.evaluation import EvaluationResult, evaluate_offer
from job_hunter.ports.repositories import OfferRepository, ProfileRepository


class ProfileRequiredError(LookupError):
    pass


class OfferRequiredError(LookupError):
    pass


class EvaluationService:
    def __init__(
        self,
        profile_repository: ProfileRepository,
        offer_repository: OfferRepository,
    ) -> None:
        self._profile_repository = profile_repository
        self._offer_repository = offer_repository

    def evaluate_offer(self, offer_id: str) -> EvaluationResult:
        profile = self._profile_repository.get()
        if profile is None:
            raise ProfileRequiredError("No hay perfil vigente")

        offer = self._offer_repository.get(offer_id)
        if offer is None:
            raise OfferRequiredError(offer_id)

        return evaluate_offer(offer, profile)
