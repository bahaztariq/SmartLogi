from typing import Protocol
from uuid import UUID

from smartlogi.modules.historique_livraison.models import HistoriqueLivraisonModel


class HistoriqueRepositoryPort(Protocol):
    def append(self, *, colis_id: UUID, statut: str, commentaire: str | None = None) -> HistoriqueLivraisonModel: ...
    def list_by_colis(self, colis_id: UUID, *, limit: int, offset: int) -> tuple[list[HistoriqueLivraisonModel], int]: ...
