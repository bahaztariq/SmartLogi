from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from smartlogi.infrastructure.database import Base


class ZoneModel(Base):
    __tablename__ = "zones"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nom: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    code_postal: Mapped[str] = mapped_column(String(20), nullable=False, index=True)

    livreurs = relationship("LivreurModel", back_populates="zone")
    colis = relationship("ColisModel", back_populates="zone")
