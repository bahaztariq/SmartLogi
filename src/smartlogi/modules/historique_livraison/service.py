from uuid import UUID

from smartlogi.core.exceptions import NotFoundError
from smartlogi.core.logging import get_logger
from smartlogi.modules.colis.ports import ColisRepositoryPort
from smartlogi.modules.historique_livraison.mapper import to_out
from smartlogi.modules.historique_livraison.ports import HistoriqueRepositoryPort
from smartlogi.modules.historique_livraison.schemas import HistoriqueOut

logger = get_logger(__name__)


class HistoriqueService:
    def __init__(self, repository: HistoriqueRepositoryPort, colis_repository: ColisRepositoryPort) -> None:
        self.repository = repository
        self.colis_repository = colis_repository

    def append(self, *, colis_id: UUID, statut: str, commentaire: str | None = None) -> None:
        self.repository.append(colis_id=colis_id, statut=statut, commentaire=commentaire)
        logger.info("Historique appended colis_id=%s statut=%s", colis_id, statut)

    def list_by_colis(self, colis_id: UUID, *, limit: int, offset: int) -> tuple[list[HistoriqueOut], int]:
        colis = self.colis_repository.get_by_id(colis_id)
        if colis is None:
            raise NotFoundError(f"Colis {colis_id} not found")
        items, total = self.repository.list_by_colis(colis_id, limit=limit, offset=offset)
        return [to_out(i) for i in items], total
