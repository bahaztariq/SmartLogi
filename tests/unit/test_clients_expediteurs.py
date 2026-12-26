from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import pytest

from smartlogi.core.exceptions import NotFoundError
from smartlogi.modules.clients_expediteurs.schemas import (
    ClientExpediteurCreate,
    ClientExpediteurUpdate,
)
from smartlogi.modules.clients_expediteurs.service import ClientExpediteurService


def client(**extra):
    data = {"id": uuid4(), "nom": "Alami", "prenom": "Sara", "email": "sara@test.ma", "telephone": "06", "adresse": "Casa"}
    return SimpleNamespace(**(data | extra))


def test_client_service_crud():
    repo = Mock()
    service = ClientExpediteurService(repo)
    repo.create.return_value = client()
    repo.get_by_id.return_value = client()
    repo.list.return_value = ([client()], 1)
    repo.update.return_value = client(adresse="Rabat")

    body = ClientExpediteurCreate(nom="Alami", prenom="Sara", email="sara@test.ma", telephone="06", adresse="Casa")
    assert service.create(body).email == "sara@test.ma"
    assert service.get(uuid4()).nom == "Alami"
    assert service.list(limit=10, offset=0, sort_by="id", sort_order="asc", search=None)[1] == 1
    assert service.update(uuid4(), ClientExpediteurUpdate(adresse="Rabat")).adresse == "Rabat"
    service.delete(uuid4())


def test_client_service_not_found():
    repo = Mock()
    repo.get_by_id.return_value = None
    repo.update.return_value = None
    repo.delete.return_value = False
    service = ClientExpediteurService(repo)

    with pytest.raises(NotFoundError):
        service.get(uuid4())
    with pytest.raises(NotFoundError):
        service.update(uuid4(), ClientExpediteurUpdate(nom="x"))
    with pytest.raises(NotFoundError):
        service.delete(uuid4())
