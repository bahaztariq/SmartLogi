from uuid import UUID

from smartlogi.core.exceptions import NotFoundError
from smartlogi.core.logging import get_logger
from smartlogi.modules.destinataires.mapper import to_out
from smartlogi.modules.destinataires.ports import DestinataireRepositoryPort
from smartlogi.modules.destinataires.schemas import (
    DestinataireCreate,
    DestinataireOut,
    DestinataireUpdate,
)

logger = get_logger(__name__)


class DestinataireService:
    def __init__(self, repository: DestinataireRepositoryPort) -> None:
        self.repository = repository

    def create(self, payload: DestinataireCreate) -> DestinataireOut:
        obj = self.repository.create(payload)
        logger.info("Destinataire created id=%s", obj.id)
        return to_out(obj)

    def get(self, dest_id: UUID) -> DestinataireOut:
        obj = self.repository.get_by_id(dest_id)
        if obj is None:
            raise NotFoundError(f"Destinataire {dest_id} not found")
        return to_out(obj)

    def list(self, *, limit: int, offset: int, sort_by: str, sort_order: str, search: str | None):
        items, total = self.repository.list(limit=limit, offset=offset, sort_by=sort_by, sort_order=sort_order, search=search)
        return [to_out(i) for i in items], total

    def update(self, dest_id: UUID, payload: DestinataireUpdate) -> DestinataireOut:
        obj = self.repository.update(dest_id, payload)
        if obj is None:
            raise NotFoundError(f"Destinataire {dest_id} not found")
        logger.info("Destinataire updated id=%s", dest_id)
        return to_out(obj)

    def delete(self, dest_id: UUID) -> None:
        if not self.repository.delete(dest_id):
            raise NotFoundError(f"Destinataire {dest_id} not found")
        logger.info("Destinataire deleted id=%s", dest_id)
