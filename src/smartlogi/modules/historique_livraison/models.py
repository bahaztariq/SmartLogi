from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, String, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from smartlogi.infrastructure.database import Base


class HistoriqueLivraisonModel(Base):
    __tablename__ = "historiques_livraison"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    id_colis: Mapped[UUID] = mapped_column(ForeignKey("colis.id", ondelete="CASCADE"), nullable=False, index=True)
    statut: Mapped[str] = mapped_column(String(50), nullable=False)
    date_changement: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    commentaire: Mapped[str | None] = mapped_column(Text, nullable=True)

    colis = relationship("ColisModel", back_populates="historiques")
