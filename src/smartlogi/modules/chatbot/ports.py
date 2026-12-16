from typing import Protocol

from smartlogi.modules.chatbot.schemas import ChatbotRequest, ChatbotResponse


class ChatbotClientPort(Protocol):
    def ask(self, payload: ChatbotRequest) -> ChatbotResponse: ...
