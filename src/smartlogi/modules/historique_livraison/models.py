from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from smartlogi.infrastructure.database import Base


class HistoriqueLivraisonModel(Base):
    __tablename__ = "historiques_livraison"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id_colis: Mapped[int] = mapped_column(ForeignKey("colis.id", ondelete="CASCADE"), nullable=False, index=True)
    statut: Mapped[str] = mapped_column(String(50), nullable=False)
    date_changement: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    commentaire: Mapped[str | None] = mapped_column(Text, nullable=True)

    colis = relationship("ColisModel", back_populates="historiques")
