from pydantic import BaseModel, Field


class ChatbotRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    role: str | None = Field(default="user", description="expediteur, destinataire, livreur, gestionnaire")


class ChatbotResponse(BaseModel):
    reply: str
    model: str | None = None
