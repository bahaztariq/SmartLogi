from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
import pytest
from pydantic import SecretStr

from smartlogi.core.config import get_settings
from smartlogi.modules.auth.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)

settings = get_settings().model_copy(update={"secret_key": SecretStr("unit-test-secret-key-0123456789abcdef")})


def test_password_is_hashed_and_verified():
    hashed = hash_password("password123")

    assert hashed != "password123"
    assert hashed.startswith("$argon2")
    assert verify_password("password123", hashed)
    assert not verify_password("wrong", hashed)


def test_valid_token_contains_sub_role_exp():
    user_id = uuid4()
    payload = decode_access_token(create_access_token(user_id, "LIVREUR", settings), settings)

    assert payload["sub"] == str(user_id)
    assert payload["role"] == "LIVREUR"
    assert "exp" in payload


def test_expired_token_is_rejected():
    expired = jwt.encode(
        {"sub": str(uuid4()), "role": "LIVREUR", "exp": datetime.now(UTC) - timedelta(minutes=1)},
        settings.secret_key.get_secret_value(),
        algorithm="HS256",
    )
    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(expired, settings)


def test_tampered_token_is_rejected():
    token = create_access_token(uuid4(), "CLIENT_EXPEDITEUR", settings)
    other_settings = settings.model_copy(update={"secret_key": SecretStr("another-secret-key-0123456789abcdef")})
    with pytest.raises(jwt.InvalidSignatureError):
        decode_access_token(token, other_settings)

    header, payload, signature = token.split(".")
    with pytest.raises(jwt.PyJWTError):
        decode_access_token(f"{header}.{payload}x.{signature}", settings)
