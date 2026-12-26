from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import pytest

from smartlogi.core.exceptions import NotFoundError
from smartlogi.modules.livreurs.schemas import LivreurCreate, LivreurUpdate
from smartlogi.modules.livreurs.service import LivreurService


def livreur(**extra):
    data = {"id": uuid4(), "nom": "Benali", "prenom": "Omar", "telephone": "06", "vehicule": "Moto", "id_zone": None}
    return SimpleNamespace(**(data | extra))


def test_livreur_service_crud():
    repo, zones = Mock(), Mock()
    service = LivreurService(repo, zones)
    repo.create.return_value = livreur()
    repo.get_by_id.return_value = livreur()
    repo.list.return_value = ([livreur()], 1)
    repo.update.return_value = livreur(vehicule="Voiture")

    assert service.create(LivreurCreate(nom="Benali", prenom="Omar", telephone="06", vehicule="Moto")).nom == "Benali"
    assert service.get(uuid4()).prenom == "Omar"
    assert service.list(limit=10, offset=0, sort_by="id", sort_order="asc", search=None, zone_id=None)[1] == 1
    assert service.update(uuid4(), LivreurUpdate(vehicule="Voiture", id_zone=uuid4())).vehicule == "Voiture"
    service.delete(uuid4())


def test_livreur_service_errors():
    repo, zones = Mock(), Mock()
    service = LivreurService(repo, zones)
    zones.get_by_id.return_value = None
    repo.get_by_id.return_value = None
    repo.update.return_value = None
    repo.delete.return_value = False

    with pytest.raises(NotFoundError):  # unknown zone
        service.create(LivreurCreate(nom="a", prenom="b", telephone="06", vehicule="Moto", id_zone=uuid4()))
    with pytest.raises(NotFoundError):
        service.get(uuid4())
    with pytest.raises(NotFoundError):
        service.update(uuid4(), LivreurUpdate(nom="x"))
    with pytest.raises(NotFoundError):
        service.delete(uuid4())
