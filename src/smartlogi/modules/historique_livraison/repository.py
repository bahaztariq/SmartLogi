from uuid import UUID

from sqlalchemy import asc, func, select
from sqlalchemy.orm import Session

from smartlogi.modules.historique_livraison.models import HistoriqueLivraisonModel


class SqlAlchemyHistoriqueRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def append(self, *, colis_id: UUID, statut: str, commentaire: str | None = None) -> HistoriqueLivraisonModel:
        obj = HistoriqueLivraisonModel(id_colis=colis_id, statut=statut, commentaire=commentaire)
        self.session.add(obj)
        self.session.flush()
        self.session.refresh(obj)
        return obj

    def list_by_colis(self, colis_id: UUID, *, limit: int, offset: int):
        base = select(HistoriqueLivraisonModel).where(HistoriqueLivraisonModel.id_colis == colis_id)
        total = self.session.scalar(select(func.count()).select_from(base.subquery())) or 0
        stmt = base.order_by(asc(HistoriqueLivraisonModel.date_changement), asc(HistoriqueLivraisonModel.id)).offset(offset).limit(limit)
        return list(self.session.scalars(stmt).all()), total
