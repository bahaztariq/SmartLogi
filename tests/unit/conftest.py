from datetime import UTC, datetime
from types import SimpleNamespace
from uuid import uuid4

import pytest

from smartlogi.modules.auth.models import Role


def make_user(role: Role, **extra):
    data = {"id": uuid4(), "role": role, "id_livreur": None, "id_client_expediteur": None}
    return SimpleNamespace(**(data | extra))


def make_colis(**extra):
    data = {
        "id": uuid4(),
        "description": "Livres",
        "poids": 1.5,
        "statut": "créé",
        "priorite": "normale",
        "ville_destination": "Rabat",
        "id_livreur": None,
        "id_client_expediteur": uuid4(),
        "id_destinataire": uuid4(),
        "id_zone": None,
        "date_creation": datetime(2026, 1, 1, tzinfo=UTC),
        "historiques": [],
    }
    return SimpleNamespace(**(data | extra))


@pytest.fixture
def gestionnaire():
    return make_user(Role.GESTIONNAIRE)
