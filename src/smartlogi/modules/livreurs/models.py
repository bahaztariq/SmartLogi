from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from smartlogi.infrastructure.database import Base


class LivreurModel(Base):
    __tablename__ = "livreurs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nom: Mapped[str] = mapped_column(String(100), nullable=False)
    prenom: Mapped[str] = mapped_column(String(100), nullable=False)
    telephone: Mapped[str] = mapped_column(String(30), nullable=False)
    vehicule: Mapped[str] = mapped_column(String(100), nullable=False)
    id_zone: Mapped[int | None] = mapped_column(ForeignKey("zones.id", ondelete="SET NULL"), nullable=True, index=True)

    zone = relationship("ZoneModel", back_populates="livreurs")
    colis = relationship("ColisModel", back_populates="livreur")
