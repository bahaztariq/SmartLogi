from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ClientExpediteurBase(BaseModel):
    nom: str = Field(..., min_length=1, max_length=100)
    prenom: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    telephone: str = Field(..., min_length=1, max_length=30)
    adresse: str = Field(..., min_length=1, max_length=255)


class ClientExpediteurCreate(ClientExpediteurBase):
    pass


class ClientExpediteurUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=1, max_length=100)
    prenom: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = None
    telephone: str | None = Field(default=None, min_length=1, max_length=30)
    adresse: str | None = Field(default=None, min_length=1, max_length=255)


class ClientExpediteurOut(ClientExpediteurBase):
    id: UUID

    model_config = ConfigDict(from_attributes=True)
