from uuid import UUID

from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import Session

from smartlogi.modules.colis.models import ColisModel, StatutColis
from smartlogi.modules.colis.schemas import ColisCreate, ColisUpdate


class SqlAlchemyColisRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, payload: ColisCreate) -> ColisModel:
        obj = ColisModel(
            description=payload.description,
            poids=payload.poids,
            statut=StatutColis.CREE.value,
            priorite=payload.priorite.value,
            ville_destination=payload.ville_destination,
            id_livreur=payload.id_livreur,
            id_client_expediteur=payload.id_client_expediteur,
            id_destinataire=payload.id_destinataire,
            id_zone=payload.id_zone,
        )
        self.session.add(obj)
        self.session.flush()
        self.session.refresh(obj)
        return obj

    def get_by_id(self, colis_id: UUID) -> ColisModel | None:
        return self.session.get(ColisModel, colis_id)

    def list(
        self,
        *,
        limit: int,
        offset: int,
        sort_by: str,
        sort_order: str,
        search: str | None,
        statut: str | None,
        zone_id: UUID | None,
        ville: str | None,
        priorite: str | None,
        client_id: UUID | None,
        destinataire_id: UUID | None,
        livreur_id: UUID | None,
    ) -> tuple[list[ColisModel], int]:
        stmt = select(ColisModel)
        count_stmt = select(func.count()).select_from(ColisModel)
        filters = []
        if search:
            p = f"%{search}%"
            filters.append(or_(ColisModel.description.ilike(p), ColisModel.ville_destination.ilike(p)))
        if statut:
            filters.append(ColisModel.statut == statut)
        if zone_id is not None:
            filters.append(ColisModel.id_zone == zone_id)
        if ville:
            filters.append(ColisModel.ville_destination.ilike(f"%{ville}%"))
        if priorite:
            filters.append(ColisModel.priorite == priorite)
        if client_id is not None:
            filters.append(ColisModel.id_client_expediteur == client_id)
        if destinataire_id is not None:
            filters.append(ColisModel.id_destinataire == destinataire_id)
        if livreur_id is not None:
            filters.append(ColisModel.id_livreur == livreur_id)

        for f in filters:
            stmt = stmt.where(f)
            count_stmt = count_stmt.where(f)

        total = self.session.scalar(count_stmt) or 0
        sort_column = getattr(ColisModel, sort_by, ColisModel.id)
        order = desc(sort_column) if sort_order.lower() == "desc" else asc(sort_column)
        stmt = stmt.order_by(order).offset(offset).limit(limit)
        return list(self.session.scalars(stmt).all()), total

    def update(self, colis_id: UUID, payload: ColisUpdate) -> ColisModel | None:
        obj = self.get_by_id(colis_id)
        if obj is None:
            return None
        data = payload.model_dump(exclude_unset=True)
        for field, value in data.items():
            if hasattr(value, "value"):
                value = value.value
            setattr(obj, field, value)
        self.session.flush()
        self.session.refresh(obj)
        return obj

    def set_status(self, colis_id: UUID, statut: str) -> ColisModel | None:
        obj = self.get_by_id(colis_id)
        if obj is None:
            return None
        obj.statut = statut
        self.session.flush()
        self.session.refresh(obj)
        return obj

    def assign_livreur(self, colis_id: UUID, livreur_id: UUID) -> ColisModel | None:
        obj = self.get_by_id(colis_id)
        if obj is None:
            return None
        obj.id_livreur = livreur_id
        self.session.flush()
        self.session.refresh(obj)
        return obj

    def delete(self, colis_id: UUID) -> bool:
        obj = self.get_by_id(colis_id)
        if obj is None:
            return False
        self.session.delete(obj)
        self.session.flush()
        return True
