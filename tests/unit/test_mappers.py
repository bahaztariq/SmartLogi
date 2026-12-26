from datetime import UTC, datetime
from types import SimpleNamespace
from uuid import uuid4

from smartlogi.modules.auth import mapper as auth_mapper
from smartlogi.modules.colis import mapper as colis_mapper
from smartlogi.modules.colis.models import PrioriteColis
from smartlogi.modules.colis.schemas import ColisUpdate
from smartlogi.modules.zones import mapper as zone_mapper
from smartlogi.modules.zones.schemas import ZoneCreate, ZoneUpdate
from tests.unit.conftest import make_colis


def test_colis_to_out():
    colis = make_colis()
    out = colis_mapper.to_out(colis)
    assert out.id == colis.id
    assert out.statut == "créé"


def test_colis_apply_update_converts_enums():
    colis = make_colis()
    colis_mapper.apply_update(colis, ColisUpdate(priorite=PrioriteColis.HAUTE, description="Vêtements"))
    assert colis.priorite == "haute"
    assert colis.description == "Vêtements"
    assert colis.ville_destination == "Rabat"  # untouched


def test_user_to_out_hides_password():
    user = SimpleNamespace(
        id=uuid4(), email="a@test.ma", hashed_password="secret", role="GESTIONNAIRE", is_active=True,
        created_at=datetime.now(UTC), id_livreur=None, id_client_expediteur=None,
    )
    assert "hashed_password" not in auth_mapper.to_out(user).model_dump()


def test_zone_mappers():
    model = zone_mapper.zone_create_to_model(ZoneCreate(nom="Centre", code_postal="20000"))
    zone_mapper.apply_zone_update(model, ZoneUpdate(nom="Maarif"))
    assert (model.nom, model.code_postal) == ("Maarif", "20000")
