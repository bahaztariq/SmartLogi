from tests.integration.conftest import (
    create_colis,
    create_destinataire,
    create_livreur_with_account,
    register_client,
)

STATUTS = ["collecté", "en stock", "en transit", "livré"]


def test_full_colis_lifecycle(client, gestionnaire_headers):
    # client creates a request
    client_headers = register_client(client, "sara@test.ma")
    destinataire_id = create_destinataire(client, client_headers)
    colis = create_colis(client, client_headers, destinataire_id)
    assert colis["statut"] == "créé"

    # gestionnaire assigns a livreur
    livreur_id, livreur_headers = create_livreur_with_account(client, gestionnaire_headers, "omar@test.ma")
    response = client.patch(
        f"/api/v1/colis/{colis['id']}/assign", json={"id_livreur": livreur_id}, headers=gestionnaire_headers
    )
    assert response.status_code == 200
    assert response.json()["id_livreur"] == livreur_id

    # livreur moves it through every status
    for statut in STATUTS:
        response = client.patch(f"/api/v1/colis/{colis['id']}/statut", json={"statut": statut}, headers=livreur_headers)
        assert response.status_code == 200, response.text
        assert response.json()["statut"] == statut

    # history: created + assigned + 4 status changes
    historique = client.get(f"/api/v1/historique/colis/{colis['id']}", headers=gestionnaire_headers).json()
    assert historique["total"] == 6
    assert historique["items"][-1]["statut"] == "livré"


def test_invalid_status_transition_returns_400(client, gestionnaire_headers):
    client_headers = register_client(client, "sara@test.ma")
    colis = create_colis(client, client_headers, create_destinataire(client, client_headers))

    response = client.patch(f"/api/v1/colis/{colis['id']}/statut", json={"statut": "livré"}, headers=gestionnaire_headers)

    assert response.status_code == 400


def test_client_only_sees_his_own_colis(client):
    sara = register_client(client, "sara@test.ma")
    karim = register_client(client, "karim@test.ma")
    sara_colis = create_colis(client, sara, create_destinataire(client, sara))
    create_colis(client, karim, create_destinataire(client, karim))

    listing = client.get("/api/v1/colis", headers=sara).json()
    assert listing["total"] == 1
    assert listing["items"][0]["id"] == sara_colis["id"]

    assert client.get(f"/api/v1/colis/{sara_colis['id']}", headers=karim).status_code == 403


def test_client_cannot_change_status_or_assign(client):
    sara = register_client(client, "sara@test.ma")
    colis = create_colis(client, sara, create_destinataire(client, sara))

    assert client.patch(f"/api/v1/colis/{colis['id']}/statut", json={"statut": "collecté"}, headers=sara).status_code == 403
    assert client.delete(f"/api/v1/colis/{colis['id']}", headers=sara).status_code == 403


def test_livreur_only_sees_and_updates_assigned_colis(client, gestionnaire_headers):
    sara = register_client(client, "sara@test.ma")
    destinataire_id = create_destinataire(client, sara)
    assigned = create_colis(client, sara, destinataire_id)
    other = create_colis(client, sara, destinataire_id)
    livreur_id, livreur = create_livreur_with_account(client, gestionnaire_headers, "omar@test.ma")
    client.patch(f"/api/v1/colis/{assigned['id']}/assign", json={"id_livreur": livreur_id}, headers=gestionnaire_headers)

    listing = client.get("/api/v1/colis", headers=livreur).json()
    assert [c["id"] for c in listing["items"]] == [assigned["id"]]

    response = client.patch(f"/api/v1/colis/{other['id']}/statut", json={"statut": "collecté"}, headers=livreur)
    assert response.status_code == 403


def test_pagination_and_filters(client, gestionnaire_headers):
    sara = register_client(client, "sara@test.ma")
    destinataire_id = create_destinataire(client, sara)
    for ville in ["Rabat", "Rabat", "Fès"]:
        create_colis(client, sara, destinataire_id, ville_destination=ville, priorite="haute")

    page = client.get("/api/v1/colis?page=1&size=2", headers=gestionnaire_headers).json()
    assert page["total"] == 3
    assert len(page["items"]) == 2
    assert page["pages"] == 2

    rabat = client.get("/api/v1/colis?ville=Rabat", headers=gestionnaire_headers).json()
    assert rabat["total"] == 2

    created = client.get("/api/v1/colis?statut=créé&priorite=haute", headers=gestionnaire_headers).json()
    assert created["total"] == 3


def test_gestionnaire_crud_on_colis(client, gestionnaire_headers):
    sara = register_client(client, "sara@test.ma")
    me = client.get("/api/v1/auth/me", headers=sara).json()
    destinataire_id = create_destinataire(client, gestionnaire_headers)

    colis = create_colis(client, gestionnaire_headers, destinataire_id, id_client_expediteur=me["id_client_expediteur"])
    url = f"/api/v1/colis/{colis['id']}"

    assert client.patch(url, json={"description": "Vêtements"}, headers=gestionnaire_headers).json()["description"] == "Vêtements"
    assert client.delete(url, headers=gestionnaire_headers).status_code == 204
    assert client.get(url, headers=gestionnaire_headers).status_code == 404
