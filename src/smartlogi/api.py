from fastapi import APIRouter

from smartlogi.modules.auth.router import router as auth_router
from smartlogi.modules.chatbot.router import router as chatbot_router
from smartlogi.modules.clients_expediteurs.router import router as clients_router
from smartlogi.modules.colis.router import public_router
from smartlogi.modules.colis.router import router as colis_router
from smartlogi.modules.destinataires.router import router as destinataires_router
from smartlogi.modules.historique_livraison.router import router as historique_router
from smartlogi.modules.livreurs.router import router as livreurs_router
from smartlogi.modules.zones.router import router as zones_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth_router)
api_router.include_router(public_router)
api_router.include_router(zones_router)
api_router.include_router(clients_router)
api_router.include_router(destinataires_router)
api_router.include_router(livreurs_router)
api_router.include_router(colis_router)
api_router.include_router(historique_router)
api_router.include_router(chatbot_router)
