from functools import lru_cache
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from smartlogi.core.config import Settings, get_settings
from smartlogi.infrastructure.database import get_db_session
from smartlogi.modules.auth.ports import UserRepositoryPort
from smartlogi.modules.auth.repository import SqlAlchemyUserRepository
from smartlogi.modules.auth.service import AuthService
from smartlogi.modules.chatbot.ports import ChatbotClientPort
from smartlogi.modules.chatbot.service import ChatbotService, HuggingFaceChatbotClient
from smartlogi.modules.clients_expediteurs.ports import ClientExpediteurRepositoryPort
from smartlogi.modules.clients_expediteurs.repository import (
    SqlAlchemyClientExpediteurRepository,
)
from smartlogi.modules.clients_expediteurs.service import ClientExpediteurService
from smartlogi.modules.colis.ports import ColisRepositoryPort
from smartlogi.modules.colis.repository import SqlAlchemyColisRepository
from smartlogi.modules.colis.service import ColisService
from smartlogi.modules.destinataires.ports import DestinataireRepositoryPort
from smartlogi.modules.destinataires.repository import SqlAlchemyDestinataireRepository
from smartlogi.modules.destinataires.service import DestinataireService
from smartlogi.modules.historique_livraison.ports import HistoriqueRepositoryPort
from smartlogi.modules.historique_livraison.repository import (
    SqlAlchemyHistoriqueRepository,
)
from smartlogi.modules.historique_livraison.service import HistoriqueService
from smartlogi.modules.livreurs.ports import LivreurRepositoryPort
from smartlogi.modules.livreurs.repository import SqlAlchemyLivreurRepository
from smartlogi.modules.livreurs.service import LivreurService
from smartlogi.modules.zones.ports import ZoneRepositoryPort
from smartlogi.modules.zones.repository import SqlAlchemyZoneRepository
from smartlogi.modules.zones.service import ZoneService

DbSession = Annotated[Session, Depends(get_db_session)]
AppSettings = Annotated[Settings, Depends(get_settings)]


# ---------- repositories ----------

def get_zone_repository(session: DbSession) -> ZoneRepositoryPort:
    return SqlAlchemyZoneRepository(session)


def get_client_expediteur_repository(session: DbSession) -> ClientExpediteurRepositoryPort:
    return SqlAlchemyClientExpediteurRepository(session)


def get_destinataire_repository(session: DbSession) -> DestinataireRepositoryPort:
    return SqlAlchemyDestinataireRepository(session)


def get_livreur_repository(session: DbSession) -> LivreurRepositoryPort:
    return SqlAlchemyLivreurRepository(session)


def get_colis_repository(session: DbSession) -> ColisRepositoryPort:
    return SqlAlchemyColisRepository(session)


def get_historique_repository(session: DbSession) -> HistoriqueRepositoryPort:
    return SqlAlchemyHistoriqueRepository(session)


def get_user_repository(session: DbSession) -> UserRepositoryPort:
    return SqlAlchemyUserRepository(session)


# ---------- services ----------

def get_zone_service(
    repository: Annotated[ZoneRepositoryPort, Depends(get_zone_repository)],
) -> ZoneService:
    return ZoneService(repository)


def get_client_expediteur_service(
    repository: Annotated[ClientExpediteurRepositoryPort, Depends(get_client_expediteur_repository)],
) -> ClientExpediteurService:
    return ClientExpediteurService(repository)


def get_destinataire_service(
    repository: Annotated[DestinataireRepositoryPort, Depends(get_destinataire_repository)],
) -> DestinataireService:
    return DestinataireService(repository)


def get_livreur_service(
    repository: Annotated[LivreurRepositoryPort, Depends(get_livreur_repository)],
    zone_repository: Annotated[ZoneRepositoryPort, Depends(get_zone_repository)],
) -> LivreurService:
    return LivreurService(repository, zone_repository)


def get_historique_service(
    repository: Annotated[HistoriqueRepositoryPort, Depends(get_historique_repository)],
    colis_repository: Annotated[ColisRepositoryPort, Depends(get_colis_repository)],
) -> HistoriqueService:
    return HistoriqueService(repository, colis_repository)


def get_colis_service(
    repository: Annotated[ColisRepositoryPort, Depends(get_colis_repository)],
    historique_repository: Annotated[HistoriqueRepositoryPort, Depends(get_historique_repository)],
    client_repository: Annotated[ClientExpediteurRepositoryPort, Depends(get_client_expediteur_repository)],
    destinataire_repository: Annotated[DestinataireRepositoryPort, Depends(get_destinataire_repository)],
    livreur_repository: Annotated[LivreurRepositoryPort, Depends(get_livreur_repository)],
    zone_repository: Annotated[ZoneRepositoryPort, Depends(get_zone_repository)],
) -> ColisService:
    # HistoriqueRepository also satisfies HistoriqueWriterPort (append method)
    return ColisService(
        repository=repository,
        historique_writer=historique_repository,
        client_repository=client_repository,
        destinataire_repository=destinataire_repository,
        livreur_repository=livreur_repository,
        zone_repository=zone_repository,
    )


def get_auth_service(
    user_repository: Annotated[UserRepositoryPort, Depends(get_user_repository)],
    client_repository: Annotated[ClientExpediteurRepositoryPort, Depends(get_client_expediteur_repository)],
    livreur_repository: Annotated[LivreurRepositoryPort, Depends(get_livreur_repository)],
    settings: AppSettings,
) -> AuthService:
    return AuthService(user_repository, client_repository, livreur_repository, settings)


# ---------- chatbot ----------

@lru_cache
def get_chatbot_client() -> ChatbotClientPort:
    # One shared client: connecting to the HF Space is slow, so do it once.
    return HuggingFaceChatbotClient(get_settings())


def get_chatbot_service(
    client: Annotated[ChatbotClientPort, Depends(get_chatbot_client)],
) -> ChatbotService:
    return ChatbotService(client)
