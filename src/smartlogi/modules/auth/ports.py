from typing import Protocol
from uuid import UUID

from smartlogi.modules.auth.models import UserModel


class UserRepositoryPort(Protocol):
    def get_by_id(self, user_id: UUID) -> UserModel | None: ...
    def get_by_email(self, email: str) -> UserModel | None: ...
    def create(
        self,
        *,
        email: str,
        hashed_password: str,
        role: str,
        id_livreur: UUID | None = None,
        id_client_expediteur: UUID | None = None,
    ) -> UserModel: ...
