from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from smartlogi.modules.colis.models import PrioriteColis, StatutColis


class ColisBase(BaseModel):
    description: str = Field(..., min_length=1)
    poids: Decimal = Field(..., gt=0)
    priorite: PrioriteColis = PrioriteColis.NORMALE
    ville_destination: str = Field(..., min_length=1, max_length=100)
    id_client_expediteur: int
    id_destinataire: int
    id_zone: int | None = None
    id_livreur: int | None = None


class ColisCreate(ColisBase):
    pass


class ColisUpdate(BaseModel):
    description: str | None = Field(default=None, min_length=1)
    poids: Decimal | None = Field(default=None, gt=0)
    priorite: PrioriteColis | None = None
    ville_destination: str | None = Field(default=None, min_length=1, max_length=100)
    id_client_expediteur: int | None = None
    id_destinataire: int | None = None
    id_zone: int | None = None
    id_livreur: int | None = None


class ColisStatusUpdate(BaseModel):
    statut: StatutColis
    commentaire: str | None = None


class ColisAssign(BaseModel):
    id_livreur: int


class ColisOut(BaseModel):
    id: int
    description: str
    poids: Decimal
    statut: str
    priorite: str
    ville_destination: str
    id_livreur: int | None
    id_client_expediteur: int
    id_destinataire: int
    id_zone: int | None
    date_creation: datetime

    model_config = ConfigDict(from_attributes=True)
