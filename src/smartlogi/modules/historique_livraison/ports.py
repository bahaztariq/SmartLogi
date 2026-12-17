from typing import Protocol

from smartlogi.modules.historique_livraison.models import HistoriqueLivraisonModel


class HistoriqueRepositoryPort(Protocol):
    def append(self, *, colis_id: int, statut: str, commentaire: str | None = None) -> HistoriqueLivraisonModel: ...
    def list_by_colis(self, colis_id: int, *, limit: int, offset: int) -> tuple[list[HistoriqueLivraisonModel], int]: ...
