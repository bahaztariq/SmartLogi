from tests.integration.conftest import create_destinataire, register_client


def test_gestionnaire_destinataire_crud(client, gestionnaire_headers):
    url = f"/api/v1/destinataires/{create_destinataire(client, gestionnaire_headers)}"

    assert client.get("/api/v1/destinataires", headers=gestionnaire_headers).json()["total"] == 1
    assert client.patch(url, json={"adresse": "Tanger"}, headers=gestionnaire_headers).json()["adresse"] == "Tanger"
    assert client.delete(url, headers=gestionnaire_headers).status_code == 204


def test_client_can_create_but_not_list_destinataires(client):
    sara = register_client(client, "sara@test.ma")
    create_destinataire(client, sara)
    assert client.get("/api/v1/destinataires", headers=sara).status_code == 403
