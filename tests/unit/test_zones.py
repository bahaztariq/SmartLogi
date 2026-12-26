from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import pytest

from smartlogi.core.exceptions import NotFoundError
from smartlogi.modules.zones.schemas import ZoneCreate, ZoneUpdate
from smartlogi.modules.zones.service import ZoneService


def zone(**extra):
    return SimpleNamespace(**({"id": uuid4(), "nom": "Centre", "code_postal": "20000"} | extra))


def test_zone_service_crud():
    repo = Mock()
    service = ZoneService(repo)
    repo.create.return_value = zone()
    repo.get_by_id.return_value = zone()
    repo.list.return_value = ([zone(), zone()], 2)
    repo.update.return_value = zone(nom="Maarif")

    assert service.create_zone(ZoneCreate(nom="Centre", code_postal="20000")).nom == "Centre"
    assert service.get_zone(uuid4()).code_postal == "20000"
    assert service.list_zones(limit=10, offset=0, sort_by="id", sort_order="asc")[1] == 2
    assert service.update_zone(uuid4(), ZoneUpdate(nom="Maarif")).nom == "Maarif"
    service.delete_zone(uuid4())


def test_zone_service_not_found():
    repo = Mock()
    repo.get_by_id.return_value = None
    repo.update.return_value = None
    repo.delete.return_value = False
    service = ZoneService(repo)

    with pytest.raises(NotFoundError):
        service.get_zone(uuid4())
    with pytest.raises(NotFoundError):
        service.update_zone(uuid4(), ZoneUpdate(nom="x"))
    with pytest.raises(NotFoundError):
        service.delete_zone(uuid4())
