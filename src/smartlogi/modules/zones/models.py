from uuid import UUID, uuid4

from sqlalchemy import String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from smartlogi.infrastructure.database import Base


class ZoneModel(Base):
    __tablename__ = "zones"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    nom: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    code_postal: Mapped[str] = mapped_column(String(20), nullable=False, index=True)

    livreurs = relationship("LivreurModel", back_populates="zone")
    colis = relationship("ColisModel", back_populates="zone")
