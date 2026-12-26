def test_gestionnaire_zone_crud(client, gestionnaire_headers):
    created = client.post("/api/v1/zones", json={"nom": "Centre", "code_postal": "20000"}, headers=gestionnaire_headers)
    assert created.status_code == 201
    url = f"/api/v1/zones/{created.json()['id']}"

    assert client.get("/api/v1/zones", headers=gestionnaire_headers).json()["total"] == 1
    assert client.patch(url, json={"nom": "Maarif"}, headers=gestionnaire_headers).json()["nom"] == "Maarif"
    assert client.delete(url, headers=gestionnaire_headers).status_code == 204
    assert client.get(url, headers=gestionnaire_headers).status_code == 404
