from dataclasses import replace

from job_hunter.domain.offer import Offer
from job_hunter.ports.repositories import OfferRepository


class OfferNotFoundError(LookupError):
    pass


class OfferService:
    def __init__(self, repository: OfferRepository) -> None:
        self._repository = repository

    def create_offer(self, offer: Offer) -> Offer:
        return self._repository.create(offer)

    def list_offers(self) -> tuple[Offer, ...]:
        return self._repository.list()

    def get_offer(self, offer_id: str) -> Offer:
        offer = self._repository.get(offer_id)
        if offer is None:
            raise OfferNotFoundError(offer_id)
        return offer

    def update_offer(self, offer_id: str, changes: Offer) -> Offer:
        current = self.get_offer(offer_id)
        updated = replace(
            changes,
            id=current.id,
            source=current.source,
            url=current.url,
            captured_at=current.captured_at,
        )
        return self._repository.update(updated)

    def delete_offer(self, offer_id: str) -> None:
        self.get_offer(offer_id)
        self._repository.delete(offer_id)
