from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class LivreurBase(BaseModel):
    nom: str = Field(..., min_length=1, max_length=100)
    prenom: str = Field(..., min_length=1, max_length=100)
    telephone: str = Field(..., min_length=1, max_length=30)
    vehicule: str = Field(..., min_length=1, max_length=100)
    id_zone: UUID | None = None


class LivreurCreate(LivreurBase):
    pass


class LivreurUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=1, max_length=100)
    prenom: str | None = Field(default=None, min_length=1, max_length=100)
    telephone: str | None = Field(default=None, min_length=1, max_length=30)
    vehicule: str | None = Field(default=None, min_length=1, max_length=100)
    id_zone: UUID | None = None


class LivreurOut(LivreurBase):
    id: UUID

    model_config = ConfigDict(from_attributes=True)
