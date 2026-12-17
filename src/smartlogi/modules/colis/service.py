from uuid import UUID

from smartlogi.core.exceptions import NotFoundError
from smartlogi.core.logging import get_logger
from smartlogi.core.ports import HistoriqueWriterPort
from smartlogi.modules.clients_expediteurs.ports import ClientExpediteurRepositoryPort
from smartlogi.modules.colis.mapper import to_out
from smartlogi.modules.colis.models import StatutColis
from smartlogi.modules.colis.ports import ColisRepositoryPort
from smartlogi.modules.colis.schemas import (
    ColisAssign,
    ColisCreate,
    ColisOut,
    ColisStatusUpdate,
    ColisUpdate,
)
from smartlogi.modules.destinataires.ports import DestinataireRepositoryPort
from smartlogi.modules.livreurs.ports import LivreurRepositoryPort
from smartlogi.modules.zones.ports import ZoneRepositoryPort

logger = get_logger(__name__)


class ColisService:
    def __init__(
        self,
        repository: ColisRepositoryPort,
        historique_writer: HistoriqueWriterPort,
        client_repository: ClientExpediteurRepositoryPort,
        destinataire_repository: DestinataireRepositoryPort,
        livreur_repository: LivreurRepositoryPort,
        zone_repository: ZoneRepositoryPort,
    ) -> None:
        self.repository = repository
        self.historique_writer = historique_writer
        self.client_repository = client_repository
        self.destinataire_repository = destinataire_repository
        self.livreur_repository = livreur_repository
        self.zone_repository = zone_repository

    def _ensure_refs(
        self,
        *,
        client_id: UUID | None = None,
        destinataire_id: UUID | None = None,
        zone_id: UUID | None = None,
        livreur_id: UUID | None = None,
    ) -> None:
        if client_id is not None and self.client_repository.get_by_id(client_id) is None:
            raise NotFoundError(f"Client expediteur {client_id} not found")
        if destinataire_id is not None and self.destinataire_repository.get_by_id(destinataire_id) is None:
            raise NotFoundError(f"Destinataire {destinataire_id} not found")
        if zone_id is not None and self.zone_repository.get_by_id(zone_id) is None:
            raise NotFoundError(f"Zone {zone_id} not found")
        if livreur_id is not None and self.livreur_repository.get_by_id(livreur_id) is None:
            raise NotFoundError(f"Livreur {livreur_id} not found")

    def create(self, payload: ColisCreate) -> ColisOut:
        self._ensure_refs(
            client_id=payload.id_client_expediteur,
            destinataire_id=payload.id_destinataire,
            zone_id=payload.id_zone,
            livreur_id=payload.id_livreur,
        )
        colis = self.repository.create(payload)
        self.historique_writer.append(
            colis_id=colis.id,
            statut=colis.statut,
            commentaire="Colis créé",
        )
        logger.info("Colis created id=%s", colis.id)
        return to_out(colis)

    def get(self, colis_id: UUID) -> ColisOut:
        colis = self.repository.get_by_id(colis_id)
        if colis is None:
            raise NotFoundError(f"Colis {colis_id} not found")
        return to_out(colis)

    def list(self, **kwargs):
        items, total = self.repository.list(**kwargs)
        return [to_out(i) for i in items], total

    def update(self, colis_id: UUID, payload: ColisUpdate) -> ColisOut:
        data = payload.model_dump(exclude_unset=True)
        self._ensure_refs(
            client_id=data.get("id_client_expediteur"),
            destinataire_id=data.get("id_destinataire"),
            zone_id=data.get("id_zone") if "id_zone" in data else None,
            livreur_id=data.get("id_livreur") if "id_livreur" in data else None,
        )
        colis = self.repository.update(colis_id, payload)
        if colis is None:
            raise NotFoundError(f"Colis {colis_id} not found")
        logger.info("Colis updated id=%s", colis_id)
        return to_out(colis)

    def update_status(self, colis_id: UUID, payload: ColisStatusUpdate) -> ColisOut:
        colis = self.repository.set_status(colis_id, payload.statut.value)
        if colis is None:
            raise NotFoundError(f"Colis {colis_id} not found")
        self.historique_writer.append(
            colis_id=colis.id,
            statut=payload.statut.value,
            commentaire=payload.commentaire,
        )
        logger.info("Colis status updated id=%s statut=%s", colis_id, payload.statut.value)
        return to_out(colis)

    def assign_livreur(self, colis_id: UUID, payload: ColisAssign) -> ColisOut:
        self._ensure_refs(livreur_id=payload.id_livreur)
        colis = self.repository.assign_livreur(colis_id, payload.id_livreur)
        if colis is None:
            raise NotFoundError(f"Colis {colis_id} not found")
        self.historique_writer.append(
            colis_id=colis.id,
            statut=colis.statut,
            commentaire=f"Colis assigné au livreur {payload.id_livreur}",
        )
        logger.info("Colis assigned id=%s livreur_id=%s", colis_id, payload.id_livreur)
        return to_out(colis)

    def delete(self, colis_id: UUID) -> None:
        if not self.repository.delete(colis_id):
            raise NotFoundError(f"Colis {colis_id} not found")
        logger.info("Colis deleted id=%s", colis_id)
