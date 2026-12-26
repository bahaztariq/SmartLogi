from tests.integration.conftest import PASSWORD, login, register_client


def test_register_login_and_me(client):
    headers = register_client(client, "sara@test.ma")

    response = client.get("/api/v1/auth/me", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["email"] == "sara@test.ma"
    assert body["role"] == "CLIENT_EXPEDITEUR"
    assert body["id_client_expediteur"] is not None


def test_register_same_email_twice_returns_409(client):
    register_client(client, "sara@test.ma")
    response = client.post(
        "/api/v1/auth/register",
        json={"nom": "A", "prenom": "B", "email": "sara@test.ma", "password": PASSWORD, "telephone": "06", "adresse": "X"},
    )
    assert response.status_code == 409


def test_login_with_wrong_password_returns_401(client):
    register_client(client, "sara@test.ma")
    response = client.post("/api/v1/auth/login", data={"username": "sara@test.ma", "password": "wrong-pass"})
    assert response.status_code == 401


def test_protected_route_without_token_returns_401(client):
    assert client.get("/api/v1/auth/me").status_code == 401
    assert client.get("/api/v1/colis").status_code == 401


def test_protected_route_with_bad_token_returns_401(client):
    response = client.get("/api/v1/colis", headers={"Authorization": "Bearer not-a-jwt"})
    assert response.status_code == 401


def test_client_cannot_use_gestionnaire_routes_403(client):
    headers = register_client(client, "sara@test.ma")

    assert client.get("/api/v1/zones", headers=headers).status_code == 403
    assert client.get("/api/v1/livreurs", headers=headers).status_code == 403
    assert client.get("/api/v1/clients-expediteurs", headers=headers).status_code == 403


def test_gestionnaire_creates_livreur_account(client, gestionnaire_headers):
    from tests.integration.conftest import create_livreur_with_account

    livreur_id, headers = create_livreur_with_account(client, gestionnaire_headers, "omar@test.ma")

    me = client.get("/api/v1/auth/me", headers=headers).json()
    assert me["role"] == "LIVREUR"
    assert me["id_livreur"] == livreur_id


def test_only_gestionnaire_creates_livreur_accounts(client):
    headers = register_client(client, "sara@test.ma")
    response = client.post(
        "/api/v1/auth/livreurs",
        json={"email": "x@test.ma", "password": PASSWORD, "id_livreur": "00000000-0000-0000-0000-000000000000"},
        headers=headers,
    )
    assert response.status_code == 403


def test_login_is_case_insensitive_on_email(client):
    register_client(client, "sara@test.ma")
    assert login(client, "SARA@test.ma")
