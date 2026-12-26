from functools import cached_property

from gradio_client import Client

from smartlogi.core.config import Settings
from smartlogi.core.exceptions import ExternalServiceError
from smartlogi.core.logging import get_logger
from smartlogi.modules.chatbot.ports import ChatbotClientPort
from smartlogi.modules.chatbot.schemas import ChatbotRequest, ChatbotResponse

logger = get_logger(__name__)

SYSTEM_PROMPT = (
    "Tu es l'assistant support de SmartLogi (SDMS). "
    "Réponds clairement en français sur les livraisons, statuts de colis, "
    "et les démarches pour expéditeurs/destinataires/livreurs/gestionnaires."
)


class HuggingFaceChatbotClient:
    """Calls the fine-tuned model hosted on a Hugging Face Space (ZeroGPU) via gradio_client."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    @cached_property
    def client(self) -> Client:
        return Client(self.settings.chatbot_space, token=self.settings.chatbot_api_key or None)

    def ask(self, payload: ChatbotRequest) -> ChatbotResponse:
        try:
            job = self.client.submit(
                message=payload.message,
                model_name=self.settings.chatbot_model,
                system_prompt=SYSTEM_PROMPT,
                max_new_tokens=256,
                temperature=0.3,
                api_name="/generate",
            )
            reply = job.result(timeout=self.settings.chatbot_timeout_seconds)
        except Exception as exc:
            logger.exception("Chatbot API call failed")
            raise ExternalServiceError("Chatbot service unavailable", details=str(exc)) from exc

        return ChatbotResponse(reply=str(reply), model=self.settings.chatbot_model)


class ChatbotService:
    def __init__(self, client: ChatbotClientPort) -> None:
        self.client = client

    def ask(self, payload: ChatbotRequest) -> ChatbotResponse:
        logger.info("Chatbot question received role=%s", payload.role)
        return self.client.ask(payload)
