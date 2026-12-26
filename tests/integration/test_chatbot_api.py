from unittest.mock import Mock

from smartlogi.di import get_chatbot_service
from smartlogi.main import app
from smartlogi.modules.chatbot.schemas import ChatbotResponse


def test_chatbot_is_public(client):
    service = Mock()
    service.ask.return_value = ChatbotResponse(reply="Bonjour !", model="lora")
    app.dependency_overrides[get_chatbot_service] = lambda: service

    response = client.post("/api/v1/chatbot/ask", json={"message": "Salam"})

    assert response.status_code == 200
    assert response.json()["reply"] == "Bonjour !"
