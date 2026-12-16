from fastapi import APIRouter, Depends

from smartlogi.modules.chatbot.schemas import ChatbotRequest, ChatbotResponse

router = APIRouter(prefix="/chatbot", tags=["Chatbot"])


def get_service():
    from smartlogi.di import get_chatbot_service
    return get_chatbot_service


@router.post("/ask", response_model=ChatbotResponse)
def ask_chatbot(payload: ChatbotRequest, service=Depends(get_service())):
    return service.ask(payload)
