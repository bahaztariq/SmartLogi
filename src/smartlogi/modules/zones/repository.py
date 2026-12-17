from uuid import UUID

from sqlalchemy import asc, desc, func, select
from sqlalchemy.orm import Session

from smartlogi.modules.zones.models import ZoneModel
from smartlogi.modules.zones.schemas import ZoneCreate, ZoneUpdate


class SqlAlchemyZoneRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, payload: ZoneCreate) -> ZoneModel:
        zone = ZoneModel(nom=payload.nom, code_postal=payload.code_postal)
        self.session.add(zone)
        self.session.flush()
        self.session.refresh(zone)
        return zone

    def get_by_id(self, zone_id: UUID) -> ZoneModel | None:
        return self.session.get(ZoneModel, zone_id)

    def list(
        self,
        *,
        limit: int,
        offset: int,
        sort_by: str,
        sort_order: str,
    ) -> tuple[list[ZoneModel], int]:
        sort_column = getattr(ZoneModel, sort_by, ZoneModel.id)
        order_clause = desc(sort_column) if sort_order.lower() == "desc" else asc(sort_column)

        total = self.session.scalar(select(func.count()).select_from(ZoneModel)) or 0
        stmt = select(ZoneModel).order_by(order_clause).offset(offset).limit(limit)
        items = list(self.session.scalars(stmt).all())
        return items, total

    def update(self, zone_id: UUID, payload: ZoneUpdate) -> ZoneModel | None:
        zone = self.get_by_id(zone_id)
        if zone is None:
            return None
        if payload.nom is not None:
            zone.nom = payload.nom
        if payload.code_postal is not None:
            zone.code_postal = payload.code_postal
        self.session.flush()
        self.session.refresh(zone)
        return zone

    def delete(self, zone_id: UUID) -> bool:
        zone = self.get_by_id(zone_id)
        if zone is None:
            return False
        self.session.delete(zone)
        self.session.flush()
        return True
