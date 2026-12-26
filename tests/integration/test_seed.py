from pydantic import SecretStr

from smartlogi import seed
from smartlogi.core.config import get_settings
from tests.integration.conftest import TestSession, login


def test_seed_creates_first_gestionnaire_once(client, monkeypatch):
    settings = get_settings().model_copy(
        update={"gestionnaire_email": "boss@test.ma", "gestionnaire_password": SecretStr("boss12345")}
    )
    monkeypatch.setattr(seed, "get_settings", lambda: settings)
    monkeypatch.setattr(seed, "SessionLocal", TestSession)

    seed.main()
    seed.main()  # second run does nothing

    headers = login(client, "boss@test.ma", "boss12345")
    assert client.get("/api/v1/auth/me", headers=headers).json()["role"] == "GESTIONNAIRE"


def test_seed_skips_without_config(monkeypatch, capsys):
    settings = get_settings().model_copy(update={"gestionnaire_email": None, "gestionnaire_password": None})
    monkeypatch.setattr(seed, "get_settings", lambda: settings)
    seed.main()
    assert "skipping" in capsys.readouterr().out
