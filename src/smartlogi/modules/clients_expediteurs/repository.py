from uuid import UUID

from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import Session

from smartlogi.modules.clients_expediteurs.models import ClientExpediteurModel
from smartlogi.modules.clients_expediteurs.schemas import (
    ClientExpediteurCreate,
    ClientExpediteurUpdate,
)


class SqlAlchemyClientExpediteurRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, payload: ClientExpediteurCreate) -> ClientExpediteurModel:
        obj = ClientExpediteurModel(**payload.model_dump())
        self.session.add(obj)
        self.session.flush()
        self.session.refresh(obj)
        return obj

    def get_by_id(self, client_id: UUID) -> ClientExpediteurModel | None:
        return self.session.get(ClientExpediteurModel, client_id)

    def list(
        self,
        *,
        limit: int,
        offset: int,
        sort_by: str,
        sort_order: str,
        search: str | None,
    ) -> tuple[list[ClientExpediteurModel], int]:
        stmt = select(ClientExpediteurModel)
        count_stmt = select(func.count()).select_from(ClientExpediteurModel)
        if search:
            pattern = f"%{search}%"
            filt = or_(
                ClientExpediteurModel.nom.ilike(pattern),
                ClientExpediteurModel.prenom.ilike(pattern),
                ClientExpediteurModel.email.ilike(pattern),
                ClientExpediteurModel.telephone.ilike(pattern),
            )
            stmt = stmt.where(filt)
            count_stmt = count_stmt.where(filt)

        total = self.session.scalar(count_stmt) or 0
        sort_column = getattr(ClientExpediteurModel, sort_by, ClientExpediteurModel.id)
        order_clause = desc(sort_column) if sort_order.lower() == "desc" else asc(sort_column)
        stmt = stmt.order_by(order_clause).offset(offset).limit(limit)
        return list(self.session.scalars(stmt).all()), total

    def update(self, client_id: UUID, payload: ClientExpediteurUpdate) -> ClientExpediteurModel | None:
        obj = self.get_by_id(client_id)
        if obj is None:
            return None
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(obj, field, value)
        self.session.flush()
        self.session.refresh(obj)
        return obj

    def delete(self, client_id: UUID) -> bool:
        obj = self.get_by_id(client_id)
        if obj is None:
            return False
        self.session.delete(obj)
        self.session.flush()
        return True
