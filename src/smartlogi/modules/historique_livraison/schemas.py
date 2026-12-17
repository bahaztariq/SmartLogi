from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class HistoriqueCreate(BaseModel):
    id_colis: UUID
    statut: str = Field(..., min_length=1, max_length=50)
    commentaire: str | None = None


class HistoriqueOut(BaseModel):
    id: UUID
    id_colis: UUID
    statut: str
    date_changement: datetime
    commentaire: str | None = None

    model_config = ConfigDict(from_attributes=True)
