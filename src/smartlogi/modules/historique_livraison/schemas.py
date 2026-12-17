from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class HistoriqueCreate(BaseModel):
    id_colis: int
    statut: str = Field(..., min_length=1, max_length=50)
    commentaire: str | None = None


class HistoriqueOut(BaseModel):
    id: int
    id_colis: int
    statut: str
    date_changement: datetime
    commentaire: str | None = None

    model_config = ConfigDict(from_attributes=True)
