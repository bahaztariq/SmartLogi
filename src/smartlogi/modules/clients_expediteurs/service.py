from uuid import UUID

from smartlogi.core.exceptions import NotFoundError
from smartlogi.core.logging import get_logger
from smartlogi.modules.clients_expediteurs.mapper import to_out
from smartlogi.modules.clients_expediteurs.ports import ClientExpediteurRepositoryPort
from smartlogi.modules.clients_expediteurs.schemas import (
    ClientExpediteurCreate,
    ClientExpediteurOut,
    ClientExpediteurUpdate,
)

logger = get_logger(__name__)


class ClientExpediteurService:
    def __init__(self, repository: ClientExpediteurRepositoryPort) -> None:
        self.repository = repository

    def create(self, payload: ClientExpediteurCreate) -> ClientExpediteurOut:
        obj = self.repository.create(payload)
        logger.info("Client expediteur created id=%s", obj.id)
        return to_out(obj)

    def get(self, client_id: UUID) -> ClientExpediteurOut:
        obj = self.repository.get_by_id(client_id)
        if obj is None:
            raise NotFoundError(f"Client expediteur {client_id} not found")
        return to_out(obj)

    def list(
        self,
        *,
        limit: int,
        offset: int,
        sort_by: str,
        sort_order: str,
        search: str | None,
    ) -> tuple[list[ClientExpediteurOut], int]:
        items, total = self.repository.list(
            limit=limit, offset=offset, sort_by=sort_by, sort_order=sort_order, search=search
        )
        return [to_out(i) for i in items], total

    def update(self, client_id: UUID, payload: ClientExpediteurUpdate) -> ClientExpediteurOut:
        obj = self.repository.update(client_id, payload)
        if obj is None:
            raise NotFoundError(f"Client expediteur {client_id} not found")
        logger.info("Client expediteur updated id=%s", client_id)
        return to_out(obj)

    def delete(self, client_id: UUID) -> None:
        if not self.repository.delete(client_id):
            raise NotFoundError(f"Client expediteur {client_id} not found")
        logger.info("Client expediteur deleted id=%s", client_id)
