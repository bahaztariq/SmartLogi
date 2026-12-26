from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import pytest
from pydantic import SecretStr

from smartlogi.core.config import get_settings
from smartlogi.core.exceptions import ConflictError, NotFoundError, UnauthorizedError
from smartlogi.modules.auth.models import Role
from smartlogi.modules.auth.schemas import LivreurAccountCreate, RegisterRequest
from smartlogi.modules.auth.security import decode_access_token, hash_password
from smartlogi.modules.auth.service import AuthService
from tests.unit.conftest import make_user

settings = get_settings().model_copy(update={"secret_key": SecretStr("unit-test-secret-key-0123456789abcdef")})


def make_service():
    users, clients, livreurs = Mock(), Mock(), Mock()
    defaults = {"id_livreur": None, "id_client_expediteur": None, "is_active": True, "created_at": datetime.now(UTC)}
    # the fake repository returns what it received, plus the DB defaults
    users.create.side_effect = lambda **kw: SimpleNamespace(id=uuid4(), **(defaults | kw))
    return AuthService(users, clients, livreurs, settings), users, clients, livreurs


REGISTER = RegisterRequest(
    nom="Alami", prenom="Sara", email="sara@test.ma", password="password123", telephone="06", adresse="Casa"
)


def test_register_creates_client_profile_and_hashed_account():
    service, users, clients, _ = make_service()
    users.get_by_email.return_value = None
    clients.create.return_value = SimpleNamespace(id=uuid4())

    user = service.register(REGISTER)

    assert user.role == "CLIENT_EXPEDITEUR"
    assert user.id_client_expediteur == clients.create.return_value.id
    hashed = users.create.call_args.kwargs["hashed_password"]
    assert hashed != "password123"
    assert "password" not in clients.create.call_args.args[0].model_dump()


def test_register_existing_email_raises_conflict():
    service, users, clients, _ = make_service()
    users.get_by_email.return_value = make_user(Role.CLIENT_EXPEDITEUR)

    with pytest.raises(ConflictError):
        service.register(REGISTER)
    clients.create.assert_not_called()


def test_login_returns_token_with_role():
    service, users, _, _ = make_service()
    user = make_user(Role.GESTIONNAIRE, hashed_password=hash_password("password123"), is_active=True)
    users.get_by_email.return_value = user

    token = service.login("admin@test.ma", "password123")

    payload = decode_access_token(token.access_token, settings)
    assert payload["sub"] == str(user.id)
    assert payload["role"] == "GESTIONNAIRE"


@pytest.mark.parametrize("found,password,active", [(False, "password123", True), (True, "bad", True), (True, "password123", False)])
def test_login_rejects_unknown_wrong_password_or_inactive(found, password, active):
    service, users, _, _ = make_service()
    user = make_user(Role.GESTIONNAIRE, hashed_password=hash_password("password123"), is_active=active)
    users.get_by_email.return_value = user if found else None

    with pytest.raises(UnauthorizedError):
        service.login("admin@test.ma", password)


def test_create_livreur_account():
    service, users, _, livreurs = make_service()
    livreur_id = uuid4()
    livreurs.get_by_id.return_value = SimpleNamespace(id=livreur_id)
    users.get_by_email.return_value = None

    service.create_livreur_account(LivreurAccountCreate(email="omar@test.ma", password="password123", id_livreur=livreur_id))

    assert users.create.call_args.kwargs["role"] == "LIVREUR"
    assert users.create.call_args.kwargs["id_livreur"] == livreur_id


def test_create_livreur_account_unknown_livreur():
    service, _, _, livreurs = make_service()
    livreurs.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        service.create_livreur_account(LivreurAccountCreate(email="o@test.ma", password="password123", id_livreur=uuid4()))
