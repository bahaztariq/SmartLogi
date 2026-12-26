from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from smartlogi.modules.auth.models import UserModel


class SqlAlchemyUserRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, user_id: UUID) -> UserModel | None:
        return self.session.get(UserModel, user_id)

    def get_by_email(self, email: str) -> UserModel | None:
        return self.session.scalar(select(UserModel).where(UserModel.email == email.lower()))

    def create(
        self,
        *,
        email: str,
        hashed_password: str,
        role: str,
        id_livreur: UUID | None = None,
        id_client_expediteur: UUID | None = None,
    ) -> UserModel:
        obj = UserModel(
            email=email.lower(),
            hashed_password=hashed_password,
            role=role,
            id_livreur=id_livreur,
            id_client_expediteur=id_client_expediteur,
        )
        self.session.add(obj)
        self.session.flush()
        self.session.refresh(obj)
        return obj
