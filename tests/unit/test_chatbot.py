from unittest.mock import Mock

import pytest

from smartlogi.core.config import get_settings
from smartlogi.core.exceptions import ExternalServiceError
from smartlogi.modules.chatbot.schemas import ChatbotRequest, ChatbotResponse
from smartlogi.modules.chatbot.service import ChatbotService, HuggingFaceChatbotClient


def test_chatbot_service_forwards_to_client():
    client = Mock()
    client.ask.return_value = ChatbotResponse(reply="Bonjour", model="lora")

    assert ChatbotService(client).ask(ChatbotRequest(message="Salam")).reply == "Bonjour"


def test_hf_client_calls_gradio_generate():
    hf = HuggingFaceChatbotClient(get_settings())
    hf.__dict__["client"] = gradio = Mock()  # replace the cached gradio Client
    gradio.submit.return_value.result.return_value = "Votre colis est en transit."

    reply = hf.ask(ChatbotRequest(message="Où est mon colis ?"))

    assert reply.reply == "Votre colis est en transit."
    assert gradio.submit.call_args.kwargs["api_name"] == "/generate"


def test_hf_client_error_becomes_external_service_error():
    hf = HuggingFaceChatbotClient(get_settings())
    hf.__dict__["client"] = gradio = Mock()
    gradio.submit.side_effect = RuntimeError("space sleeping")

    with pytest.raises(ExternalServiceError):
        hf.ask(ChatbotRequest(message="Salam"))


def test_hf_client_builds_gradio_client(monkeypatch):
    created = {}
    monkeypatch.setattr(
        "smartlogi.modules.chatbot.service.Client", lambda src, token=None: created.update(src=src, token=token)
    )
    _ = HuggingFaceChatbotClient(get_settings().model_copy(update={"chatbot_api_key": "hf_x"})).client

    assert created == {"src": get_settings().chatbot_space, "token": "hf_x"}
