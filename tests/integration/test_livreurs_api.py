def test_gestionnaire_livreur_crud(client, gestionnaire_headers):
    body = {"nom": "Benali", "prenom": "Omar", "telephone": "0611111111", "vehicule": "Moto"}
    created = client.post("/api/v1/livreurs", json=body, headers=gestionnaire_headers)
    assert created.status_code == 201
    url = f"/api/v1/livreurs/{created.json()['id']}"

    assert client.get("/api/v1/livreurs?search=Ben", headers=gestionnaire_headers).json()["total"] == 1
    assert client.patch(url, json={"vehicule": "Voiture"}, headers=gestionnaire_headers).json()["vehicule"] == "Voiture"
    assert client.delete(url, headers=gestionnaire_headers).status_code == 204
