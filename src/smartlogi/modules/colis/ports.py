from typing import Protocol
from uuid import UUID

from smartlogi.modules.colis.models import ColisModel
from smartlogi.modules.colis.schemas import ColisCreate, ColisUpdate


class ColisRepositoryPort(Protocol):
    def create(self, payload: ColisCreate) -> ColisModel: ...
    def get_by_id(self, colis_id: UUID) -> ColisModel | None: ...
    def list(
        self,
        *,
        limit: int,
        offset: int,
        sort_by: str,
        sort_order: str,
        search: str | None,
        statut: str | None,
        zone_id: UUID | None,
        ville: str | None,
        priorite: str | None,
        client_id: UUID | None,
        destinataire_id: UUID | None,
        livreur_id: UUID | None,
    ) -> tuple[list[ColisModel], int]: ...
    def update(self, colis_id: UUID, payload: ColisUpdate) -> ColisModel | None: ...
    def set_status(self, colis_id: UUID, statut: str) -> ColisModel | None: ...
    def assign_livreur(self, colis_id: UUID, livreur_id: UUID) -> ColisModel | None: ...
    def delete(self, colis_id: UUID) -> bool: ...
