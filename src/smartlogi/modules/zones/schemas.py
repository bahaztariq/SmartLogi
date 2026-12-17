from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ZoneBase(BaseModel):
    nom: str = Field(..., min_length=1, max_length=100)
    code_postal: str = Field(..., min_length=1, max_length=20)


class ZoneCreate(ZoneBase):
    pass


class ZoneUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=1, max_length=100)
    code_postal: str | None = Field(default=None, min_length=1, max_length=20)


class ZoneOut(ZoneBase):
    id: UUID

    model_config = ConfigDict(from_attributes=True)
