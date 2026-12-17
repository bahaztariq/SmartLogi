from uuid import UUID

from smartlogi.core.exceptions import NotFoundError
from smartlogi.core.logging import get_logger
from smartlogi.modules.livreurs.mapper import to_out
from smartlogi.modules.livreurs.ports import LivreurRepositoryPort
from smartlogi.modules.livreurs.schemas import LivreurCreate, LivreurOut, LivreurUpdate
from smartlogi.modules.zones.ports import ZoneRepositoryPort

logger = get_logger(__name__)


class LivreurService:
    def __init__(self, repository: LivreurRepositoryPort, zone_repository: ZoneRepositoryPort) -> None:
        self.repository = repository
        self.zone_repository = zone_repository

    def _ensure_zone_exists(self, zone_id: UUID | None) -> None:
        if zone_id is not None and self.zone_repository.get_by_id(zone_id) is None:
            raise NotFoundError(f"Zone {zone_id} not found")

    def create(self, payload: LivreurCreate) -> LivreurOut:
        self._ensure_zone_exists(payload.id_zone)
        obj = self.repository.create(payload)
        logger.info("Livreur created id=%s", obj.id)
        return to_out(obj)

    def get(self, livreur_id: UUID) -> LivreurOut:
        obj = self.repository.get_by_id(livreur_id)
        if obj is None:
            raise NotFoundError(f"Livreur {livreur_id} not found")
        return to_out(obj)

    def list(self, *, limit: int, offset: int, sort_by: str, sort_order: str, search: str | None, zone_id: UUID | None):
        items, total = self.repository.list(limit=limit, offset=offset, sort_by=sort_by, sort_order=sort_order, search=search, zone_id=zone_id)
        return [to_out(i) for i in items], total

    def update(self, livreur_id: UUID, payload: LivreurUpdate) -> LivreurOut:
        if "id_zone" in payload.model_dump(exclude_unset=True):
            self._ensure_zone_exists(payload.id_zone)
        obj = self.repository.update(livreur_id, payload)
        if obj is None:
            raise NotFoundError(f"Livreur {livreur_id} not found")
        logger.info("Livreur updated id=%s", livreur_id)
        return to_out(obj)

    def delete(self, livreur_id: UUID) -> None:
        if not self.repository.delete(livreur_id):
            raise NotFoundError(f"Livreur {livreur_id} not found")
        logger.info("Livreur deleted id=%s", livreur_id)
