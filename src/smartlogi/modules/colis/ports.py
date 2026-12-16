from typing import Protocol

from smartlogi.modules.colis.models import ColisModel
from smartlogi.modules.colis.schemas import ColisCreate, ColisUpdate


class ColisRepositoryPort(Protocol):
    def create(self, payload: ColisCreate) -> ColisModel: ...
    def get_by_id(self, colis_id: int) -> ColisModel | None: ...
    def list(
        self,
        *,
        limit: int,
        offset: int,
        sort_by: str,
        sort_order: str,
        search: str | None,
        statut: str | None,
        zone_id: int | None,
        ville: str | None,
        priorite: str | None,
        client_id: int | None,
        destinataire_id: int | None,
        livreur_id: int | None,
    ) -> tuple[list[ColisModel], int]: ...
    def update(self, colis_id: int, payload: ColisUpdate) -> ColisModel | None: ...
    def set_status(self, colis_id: int, statut: str) -> ColisModel | None: ...
    def assign_livreur(self, colis_id: int, livreur_id: int) -> ColisModel | None: ...
    def delete(self, colis_id: int) -> bool: ...
