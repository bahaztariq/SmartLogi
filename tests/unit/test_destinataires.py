from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import pytest

from smartlogi.core.exceptions import NotFoundError
from smartlogi.modules.destinataires.schemas import (
    DestinataireCreate,
    DestinataireUpdate,
)
from smartlogi.modules.destinataires.service import DestinataireService


def destinataire(**extra):
    data = {"id": uuid4(), "nom": "Idrissi", "prenom": "Ali", "email": "ali@test.ma", "telephone": "06", "adresse": "Rabat"}
    return SimpleNamespace(**(data | extra))


def test_destinataire_service_crud():
    repo = Mock()
    service = DestinataireService(repo)
    repo.create.return_value = destinataire()
    repo.get_by_id.return_value = destinataire()
    repo.list.return_value = ([destinataire()], 1)
    repo.update.return_value = destinataire(adresse="Tanger")

    body = DestinataireCreate(nom="Idrissi", prenom="Ali", email="ali@test.ma", telephone="06", adresse="Rabat")
    assert service.create(body).nom == "Idrissi"
    assert service.get(uuid4()).prenom == "Ali"
    assert service.list(limit=10, offset=0, sort_by="id", sort_order="asc", search=None)[1] == 1
    assert service.update(uuid4(), DestinataireUpdate(adresse="Tanger")).adresse == "Tanger"
    service.delete(uuid4())


def test_destinataire_service_not_found():
    repo = Mock()
    repo.get_by_id.return_value = None
    repo.update.return_value = None
    repo.delete.return_value = False
    service = DestinataireService(repo)

    with pytest.raises(NotFoundError):
        service.get(uuid4())
    with pytest.raises(NotFoundError):
        service.update(uuid4(), DestinataireUpdate(nom="x"))
    with pytest.raises(NotFoundError):
        service.delete(uuid4())
