from uuid import UUID

from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import Session

from smartlogi.modules.livreurs.models import LivreurModel
from smartlogi.modules.livreurs.schemas import LivreurCreate, LivreurUpdate


class SqlAlchemyLivreurRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, payload: LivreurCreate) -> LivreurModel:
        obj = LivreurModel(**payload.model_dump())
        self.session.add(obj)
        self.session.flush()
        self.session.refresh(obj)
        return obj

    def get_by_id(self, livreur_id: UUID) -> LivreurModel | None:
        return self.session.get(LivreurModel, livreur_id)

    def list(self, *, limit: int, offset: int, sort_by: str, sort_order: str, search: str | None, zone_id: UUID | None):
        stmt = select(LivreurModel)
        count_stmt = select(func.count()).select_from(LivreurModel)
        filters = []
        if search:
            p = f"%{search}%"
            filters.append(or_(LivreurModel.nom.ilike(p), LivreurModel.prenom.ilike(p), LivreurModel.telephone.ilike(p)))
        if zone_id is not None:
            filters.append(LivreurModel.id_zone == zone_id)
        if filters:
            for f in filters:
                stmt = stmt.where(f)
                count_stmt = count_stmt.where(f)
        total = self.session.scalar(count_stmt) or 0
        sort_column = getattr(LivreurModel, sort_by, LivreurModel.id)
        order = desc(sort_column) if sort_order.lower() == "desc" else asc(sort_column)
        stmt = stmt.order_by(order).offset(offset).limit(limit)
        return list(self.session.scalars(stmt).all()), total

    def update(self, livreur_id: UUID, payload: LivreurUpdate):
        obj = self.get_by_id(livreur_id)
        if obj is None:
            return None
        for k, v in payload.model_dump(exclude_unset=True).items():
            setattr(obj, k, v)
        self.session.flush()
        self.session.refresh(obj)
        return obj

    def delete(self, livreur_id: UUID) -> bool:
        obj = self.get_by_id(livreur_id)
        if obj is None:
            return False
        self.session.delete(obj)
        self.session.flush()
        return True
