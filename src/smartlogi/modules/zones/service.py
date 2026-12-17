from uuid import UUID

from smartlogi.core.exceptions import NotFoundError
from smartlogi.core.logging import get_logger
from smartlogi.modules.zones.mapper import zone_model_to_out
from smartlogi.modules.zones.ports import ZoneRepositoryPort
from smartlogi.modules.zones.schemas import ZoneCreate, ZoneOut, ZoneUpdate

logger = get_logger(__name__)


class ZoneService:
    def __init__(self, repository: ZoneRepositoryPort) -> None:
        self.repository = repository

    def create_zone(self, payload: ZoneCreate) -> ZoneOut:
        zone = self.repository.create(payload)
        logger.info("Zone created", extra={"zone_id": zone.id})
        return zone_model_to_out(zone)

    def get_zone(self, zone_id: UUID) -> ZoneOut:
        zone = self.repository.get_by_id(zone_id)
        if zone is None:
            raise NotFoundError(f"Zone with id {zone_id} not found")
        return zone_model_to_out(zone)

    def list_zones(
        self,
        *,
        limit: int,
        offset: int,
        sort_by: str,
        sort_order: str,
    ) -> tuple[list[ZoneOut], int]:
        items, total = self.repository.list(
            limit=limit,
            offset=offset,
            sort_by=sort_by,
            sort_order=sort_order,
        )
        return [zone_model_to_out(item) for item in items], total

    def update_zone(self, zone_id: UUID, payload: ZoneUpdate) -> ZoneOut:
        zone = self.repository.update(zone_id, payload)
        if zone is None:
            raise NotFoundError(f"Zone with id {zone_id} not found")
        logger.info("Zone updated", extra={"zone_id": zone_id})
        return zone_model_to_out(zone)

    def delete_zone(self, zone_id: UUID) -> None:
        deleted = self.repository.delete(zone_id)
        if not deleted:
            raise NotFoundError(f"Zone with id {zone_id} not found")
        logger.info("Zone deleted", extra={"zone_id": zone_id})
