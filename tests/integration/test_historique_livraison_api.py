from uuid import uuid4


def test_historique_unknown_colis_returns_404(client, gestionnaire_headers):
    response = client.get(f"/api/v1/historique/colis/{uuid4()}", headers=gestionnaire_headers)
    assert response.status_code == 404
