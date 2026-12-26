def test_gestionnaire_client_crud(client, gestionnaire_headers):
    body = {"nom": "Alami", "prenom": "Sara", "email": "sara@test.ma", "telephone": "06", "adresse": "Casa"}
    created = client.post("/api/v1/clients-expediteurs", json=body, headers=gestionnaire_headers)
    assert created.status_code == 201
    url = f"/api/v1/clients-expediteurs/{created.json()['id']}"

    assert client.get("/api/v1/clients-expediteurs", headers=gestionnaire_headers).json()["total"] == 1
    assert client.patch(url, json={"adresse": "Rabat"}, headers=gestionnaire_headers).json()["adresse"] == "Rabat"
    assert client.delete(url, headers=gestionnaire_headers).status_code == 204
