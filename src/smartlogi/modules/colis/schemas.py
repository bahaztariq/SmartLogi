from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from smartlogi.modules.colis.models import PrioriteColis, StatutColis


class ColisBase(BaseModel):
    description: str = Field(..., min_length=1)
    poids: Decimal = Field(..., gt=0)
    priorite: PrioriteColis = PrioriteColis.NORMALE
    ville_destination: str = Field(..., min_length=1, max_length=100)
    # required for a gestionnaire; a client expediteur always gets his own id
    id_client_expediteur: UUID | None = None
    id_destinataire: UUID
    id_zone: UUID | None = None
    id_livreur: UUID | None = None


class ColisCreate(ColisBase):
    pass


class ColisUpdate(BaseModel):
    description: str | None = Field(default=None, min_length=1)
    poids: Decimal | None = Field(default=None, gt=0)
    priorite: PrioriteColis | None = None
    ville_destination: str | None = Field(default=None, min_length=1, max_length=100)
    id_client_expediteur: UUID | None = None
    id_destinataire: UUID | None = None
    id_zone: UUID | None = None
    id_livreur: UUID | None = None


class ColisStatusUpdate(BaseModel):
    statut: StatutColis
    commentaire: str | None = None


class ColisAssign(BaseModel):
    id_livreur: UUID


class ColisOut(BaseModel):
    id: UUID
    description: str
    poids: Decimal
    statut: str
    priorite: str
    ville_destination: str
    id_livreur: UUID | None
    id_client_expediteur: UUID
    id_destinataire: UUID
    id_zone: UUID | None
    date_creation: datetime

    model_config = ConfigDict(from_attributes=True)


class ColisPublicStatus(BaseModel):
    statut: str
    derniere_mise_a_jour: datetime
    ville_destination: str
