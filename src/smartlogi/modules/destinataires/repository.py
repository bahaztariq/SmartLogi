from uuid import UUID

from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import Session

from smartlogi.modules.destinataires.models import DestinataireModel
from smartlogi.modules.destinataires.schemas import (
    DestinataireCreate,
    DestinataireUpdate,
)


class SqlAlchemyDestinataireRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, payload: DestinataireCreate) -> DestinataireModel:
        obj = DestinataireModel(**payload.model_dump())
        self.session.add(obj)
        self.session.flush()
        self.session.refresh(obj)
        return obj

    def get_by_id(self, dest_id: UUID) -> DestinataireModel | None:
        return self.session.get(DestinataireModel, dest_id)

    def list(self, *, limit: int, offset: int, sort_by: str, sort_order: str, search: str | None):
        stmt = select(DestinataireModel)
        count_stmt = select(func.count()).select_from(DestinataireModel)
        if search:
            p = f"%{search}%"
            filt = or_(DestinataireModel.nom.ilike(p), DestinataireModel.prenom.ilike(p), DestinataireModel.email.ilike(p), DestinataireModel.telephone.ilike(p))
            stmt = stmt.where(filt)
            count_stmt = count_stmt.where(filt)
        total = self.session.scalar(count_stmt) or 0
        sort_column = getattr(DestinataireModel, sort_by, DestinataireModel.id)
        order = desc(sort_column) if sort_order.lower() == "desc" else asc(sort_column)
        stmt = stmt.order_by(order).offset(offset).limit(limit)
        return list(self.session.scalars(stmt).all()), total

    def update(self, dest_id: UUID, payload: DestinataireUpdate):
        obj = self.get_by_id(dest_id)
        if obj is None:
            return None
        for k, v in payload.model_dump(exclude_unset=True).items():
            setattr(obj, k, v)
        self.session.flush()
        self.session.refresh(obj)
        return obj

    def delete(self, dest_id: UUID) -> bool:
        obj = self.get_by_id(dest_id)
        if obj is None:
            return False
        self.session.delete(obj)
        self.session.flush()
        return True
