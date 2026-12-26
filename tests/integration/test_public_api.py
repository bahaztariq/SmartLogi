from uuid import uuid4

from tests.integration.conftest import (
    create_colis,
    create_destinataire,
    register_client,
)


def test_public_status_without_authentication(client):
    sara = register_client(client, "sara@test.ma")
    colis = create_colis(client, sara, create_destinataire(client, sara))

    response = client.get(f"/api/v1/public/colis/{colis['id']}/statut")

    assert response.status_code == 200
    # only these 3 fields, no sensitive data
    assert set(response.json()) == {"statut", "derniere_mise_a_jour", "ville_destination"}
    assert response.json()["statut"] == "créé"
    assert response.json()["ville_destination"] == "Rabat"


def test_public_status_unknown_colis_returns_404(client):
    assert client.get(f"/api/v1/public/colis/{uuid4()}/statut").status_code == 404


def test_health_is_public(client):
    assert client.get("/health").status_code == 200
