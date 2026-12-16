import httpx

from smartlogi.core.config import Settings
from smartlogi.core.exceptions import ExternalServiceError
from smartlogi.core.logging import get_logger
from smartlogi.modules.chatbot.schemas import ChatbotRequest, ChatbotResponse

from smartlogi.modules.chatbot.ports import ChatbotClientPort

logger = get_logger(__name__)


class HuggingFaceChatbotClient:
    """Calls an OpenAI-compatible chat completions endpoint (works with vLLM/HF router)."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def ask(self, payload: ChatbotRequest) -> ChatbotResponse:
        url = self.settings.chatbot_api_url.rstrip("/")
        headers = {
            "Authorization": f"Bearer {self.settings.chatbot_api_key}",
            "Content-Type": "application/json",
        }
        body = {
            "model": self.settings.chatbot_model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "Tu es l'assistant support de SmartLogi (SDMS). "
                        "Réponds clairement en français sur les livraisons, statuts de colis, "
                        "et les démarches pour expéditeurs/destinataires/livreurs/gestionnaires."
                    ),
                },
                {"role": "user", "content": payload.message},
            ],
            "temperature": 0.2,
        }

        try:
            with httpx.Client(timeout=self.settings.chatbot_timeout_seconds) as client:
                response = client.post(url, headers=headers, json=body)
                response.raise_for_status()
        except httpx.HTTPError as exc:
            logger.exception("Chatbot API call failed")
            raise ExternalServiceError("Chatbot service unavailable", details=str(exc)) from exc

        data = response.json()
        try:
            # OpenAI-compatible shape
            reply = data["choices"][0]["message"]["content"]
        except Exception:
            # Fallbacks for other providers
            reply = data.get("reply") or data.get("generated_text") or str(data)

        return ChatbotResponse(reply=reply, model=data.get("model", self.settings.chatbot_model))


class ChatbotService:
    def __init__(self, client: ChatbotClientPort) -> None:
        self.client = client

    def ask(self, payload: ChatbotRequest) -> ChatbotResponse:
        logger.info("Chatbot question received role=%s", payload.role)
        return self.client.ask(payload)
