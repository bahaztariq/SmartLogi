from uuid import UUID

from smartlogi.core.exceptions import ForbiddenError, NotFoundError, ValidationError
from smartlogi.core.logging import get_logger
from smartlogi.core.ports import HistoriqueWriterPort
from smartlogi.modules.auth.models import Role, UserModel
from smartlogi.modules.clients_expediteurs.ports import ClientExpediteurRepositoryPort
from smartlogi.modules.colis.mapper import to_out
from smartlogi.modules.colis.models import NEXT_STATUT
from smartlogi.modules.colis.ports import ColisRepositoryPort
from smartlogi.modules.colis.schemas import (
    ColisAssign,
    ColisCreate,
    ColisOut,
    ColisPublicStatus,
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

    def _get_or_404(self, colis_id: UUID):
        colis = self.repository.get_by_id(colis_id)
        if colis is None:
            raise NotFoundError(f"Colis {colis_id} not found")
        return colis

    @staticmethod
    def _check_owner(colis, user: UserModel) -> None:
        """Livreur: only his assigned colis. Client: only his own colis."""
        if user.role == Role.LIVREUR and colis.id_livreur != user.id_livreur:
            raise ForbiddenError("This colis is not assigned to you")
        if user.role == Role.CLIENT_EXPEDITEUR and colis.id_client_expediteur != user.id_client_expediteur:
            raise ForbiddenError("This colis is not yours")

    def create(self, payload: ColisCreate, user: UserModel) -> ColisOut:
        if user.role == Role.CLIENT_EXPEDITEUR:
            # a client creates a request for himself, without choosing the livreur
            payload = payload.model_copy(
                update={"id_client_expediteur": user.id_client_expediteur, "id_livreur": None}
            )
        if payload.id_client_expediteur is None:
            raise ValidationError("id_client_expediteur is required")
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

    def get(self, colis_id: UUID, user: UserModel) -> ColisOut:
        colis = self._get_or_404(colis_id)
        self._check_owner(colis, user)
        return to_out(colis)

    def get_public_status(self, colis_id: UUID) -> ColisPublicStatus:
        colis = self._get_or_404(colis_id)
        dates = [h.date_changement for h in colis.historiques] or [colis.date_creation]
        return ColisPublicStatus(
            statut=colis.statut,
            derniere_mise_a_jour=max(dates),
            ville_destination=colis.ville_destination,
        )

    def list(self, user: UserModel, **kwargs):
        # data isolation: livreur / client only see their own colis
        if user.role == Role.LIVREUR:
            kwargs["livreur_id"] = user.id_livreur
        elif user.role == Role.CLIENT_EXPEDITEUR:
            kwargs["client_id"] = user.id_client_expediteur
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

    def update_status(self, colis_id: UUID, payload: ColisStatusUpdate, user: UserModel) -> ColisOut:
        colis = self._get_or_404(colis_id)
        self._check_owner(colis, user)
        if NEXT_STATUT.get(colis.statut) != payload.statut:
            raise ValidationError(f"Invalid status change: {colis.statut} -> {payload.statut.value}")
        colis = self.repository.set_status(colis_id, payload.statut.value)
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
