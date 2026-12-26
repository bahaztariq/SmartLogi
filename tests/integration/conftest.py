"""Integration tests run the real API on a test PostgreSQL database (TEST_DATABASE_URL)."""

import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from smartlogi.infrastructure.database import Base, get_db_session
from smartlogi.main import app
from smartlogi.modules.auth import models as _auth  # noqa: F401  (register all tables)
from smartlogi.modules.auth.models import Role, UserModel
from smartlogi.modules.auth.security import hash_password
from smartlogi.modules.chatbot import models as _chat  # noqa: F401
from smartlogi.modules.colis import models as _colis  # noqa: F401
from smartlogi.modules.historique_livraison import models as _histo  # noqa: F401
from smartlogi.modules.livreurs.models import LivreurModel

TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL", "postgresql+psycopg://postgres:postgres@localhost:5432/sdms_test"
)
engine = create_engine(TEST_DATABASE_URL)
TestSession = sessionmaker(bind=engine, expire_on_commit=False)

PASSWORD = "password123"


@pytest.fixture(scope="session", autouse=True)
def create_tables():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)


@pytest.fixture(autouse=True)
def clean_tables():
    yield
    with engine.begin() as conn:
        for table in reversed(Base.metadata.sorted_tables):
            conn.execute(table.delete())


def override_get_db_session():
    session = TestSession()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


@pytest.fixture
def client():
    app.dependency_overrides[get_db_session] = override_get_db_session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


# ---------- helpers ----------

def login(client: TestClient, email: str, password: str = PASSWORD) -> dict[str, str]:
    response = client.post("/api/v1/auth/login", data={"username": email, "password": password})
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def register_client(client: TestClient, email: str) -> dict[str, str]:
    """Registers a client expediteur and returns his auth headers."""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "nom": "Alami",
            "prenom": "Sara",
            "email": email,
            "password": PASSWORD,
            "telephone": "0600000000",
            "adresse": "Casablanca",
        },
    )
    assert response.status_code == 201, response.text
    return login(client, email)


@pytest.fixture
def gestionnaire_headers(client: TestClient) -> dict[str, str]:
    with TestSession() as session:
        session.add(UserModel(email="admin@test.ma", hashed_password=hash_password(PASSWORD), role=Role.GESTIONNAIRE))
        session.commit()
    return login(client, "admin@test.ma")


def create_livreur_with_account(client: TestClient, gestionnaire_headers, email: str):
    """Creates a livreur profile + its account. Returns (livreur_id, headers)."""
    with TestSession() as session:
        livreur = LivreurModel(nom="Benali", prenom="Omar", telephone="0611111111", vehicule="Moto")
        session.add(livreur)
        session.commit()
        livreur_id = str(livreur.id)
    response = client.post(
        "/api/v1/auth/livreurs",
        json={"email": email, "password": PASSWORD, "id_livreur": livreur_id},
        headers=gestionnaire_headers,
    )
    assert response.status_code == 201, response.text
    return livreur_id, login(client, email)


def create_destinataire(client: TestClient, headers) -> str:
    response = client.post(
        "/api/v1/destinataires",
        json={"nom": "Idrissi", "prenom": "Ali", "email": "ali@test.ma", "telephone": "0622222222", "adresse": "Rabat"},
        headers=headers,
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]


def create_colis(client: TestClient, headers, destinataire_id: str, **extra) -> dict:
    body = {"description": "Livres", "poids": "1.5", "ville_destination": "Rabat", "id_destinataire": destinataire_id}
    response = client.post("/api/v1/colis", json=body | extra, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()
