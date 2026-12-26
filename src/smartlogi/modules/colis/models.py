from datetime import datetime
from enum import StrEnum
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, Numeric, String, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from smartlogi.infrastructure.database import Base


class StatutColis(StrEnum):
    CREE = "créé"
    COLLECTE = "collecté"
    EN_STOCK = "en stock"
    EN_TRANSIT = "en transit"
    LIVRE = "livré"


# allowed status changes: each status can only move to the next one
NEXT_STATUT: dict[str, str] = {
    StatutColis.CREE: StatutColis.COLLECTE,
    StatutColis.COLLECTE: StatutColis.EN_STOCK,
    StatutColis.EN_STOCK: StatutColis.EN_TRANSIT,
    StatutColis.EN_TRANSIT: StatutColis.LIVRE,
}


class PrioriteColis(StrEnum):
    BASSE = "basse"
    NORMALE = "normale"
    HAUTE = "haute"


class ColisModel(Base):
    __tablename__ = "colis"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    poids: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    statut: Mapped[str] = mapped_column(String(30), nullable=False, default=StatutColis.CREE.value, index=True)
    priorite: Mapped[str] = mapped_column(String(20), nullable=False, default=PrioriteColis.NORMALE.value, index=True)
    ville_destination: Mapped[str] = mapped_column(String(100), nullable=False, index=True)

    id_livreur: Mapped[UUID | None] = mapped_column(ForeignKey("livreurs.id", ondelete="SET NULL"), nullable=True, index=True)
    id_client_expediteur: Mapped[UUID] = mapped_column(ForeignKey("clients_expediteurs.id", ondelete="RESTRICT"), nullable=False, index=True)
    id_destinataire: Mapped[UUID] = mapped_column(ForeignKey("destinataires.id", ondelete="RESTRICT"), nullable=False, index=True)
    id_zone: Mapped[UUID | None] = mapped_column(ForeignKey("zones.id", ondelete="SET NULL"), nullable=True, index=True)

    date_creation: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    livreur = relationship("LivreurModel", back_populates="colis")
    client_expediteur = relationship("ClientExpediteurModel", back_populates="colis")
    destinataire = relationship("DestinataireModel", back_populates="colis")
    zone = relationship("ZoneModel", back_populates="colis")
    historiques = relationship("HistoriqueLivraisonModel", back_populates="colis", cascade="all, delete-orphan")
