from smartlogi.core.config import Settings
from smartlogi.core.exceptions import ConflictError, NotFoundError, UnauthorizedError
from smartlogi.core.logging import get_logger
from smartlogi.modules.auth.mapper import to_out
from smartlogi.modules.auth.models import Role
from smartlogi.modules.auth.ports import UserRepositoryPort
from smartlogi.modules.auth.schemas import (
    LivreurAccountCreate,
    RegisterRequest,
    TokenResponse,
    UserOut,
)
from smartlogi.modules.auth.security import (
    create_access_token,
    hash_password,
    verify_password,
)
from smartlogi.modules.clients_expediteurs.ports import ClientExpediteurRepositoryPort
from smartlogi.modules.clients_expediteurs.schemas import ClientExpediteurCreate
from smartlogi.modules.livreurs.ports import LivreurRepositoryPort

logger = get_logger(__name__)


class AuthService:
    def __init__(
        self,
        user_repository: UserRepositoryPort,
        client_repository: ClientExpediteurRepositoryPort,
        livreur_repository: LivreurRepositoryPort,
        settings: Settings,
    ) -> None:
        self.user_repository = user_repository
        self.client_repository = client_repository
        self.livreur_repository = livreur_repository
        self.settings = settings

    def _ensure_email_free(self, email: str) -> None:
        if self.user_repository.get_by_email(email) is not None:
            raise ConflictError(f"Email {email} already used")

    def register(self, payload: RegisterRequest) -> UserOut:
        """Public sign-up: creates the ClientExpediteur profile and its account."""
        self._ensure_email_free(payload.email)
        client = self.client_repository.create(
            ClientExpediteurCreate(**payload.model_dump(exclude={"password"}))
        )
        user = self.user_repository.create(
            email=payload.email,
            hashed_password=hash_password(payload.password),
            role=Role.CLIENT_EXPEDITEUR.value,
            id_client_expediteur=client.id,
        )
        logger.info("User registered id=%s", user.id)
        return to_out(user)

    def login(self, email: str, password: str) -> TokenResponse:
        user = self.user_repository.get_by_email(email)
        if user is None or not verify_password(password, user.hashed_password) or not user.is_active:
            raise UnauthorizedError("Invalid email or password")
        return TokenResponse(access_token=create_access_token(user.id, user.role, self.settings))

    def create_livreur_account(self, payload: LivreurAccountCreate) -> UserOut:
        """Gestionnaire creates the login of an existing Livreur."""
        if self.livreur_repository.get_by_id(payload.id_livreur) is None:
            raise NotFoundError(f"Livreur {payload.id_livreur} not found")
        self._ensure_email_free(payload.email)
        user = self.user_repository.create(
            email=payload.email,
            hashed_password=hash_password(payload.password),
            role=Role.LIVREUR.value,
            id_livreur=payload.id_livreur,
        )
        logger.info("Livreur account created id=%s", user.id)
        return to_out(user)
