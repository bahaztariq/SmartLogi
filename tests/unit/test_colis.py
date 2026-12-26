from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import pytest

from smartlogi.core.exceptions import ForbiddenError, NotFoundError, ValidationError
from smartlogi.modules.auth.models import Role
from smartlogi.modules.colis.schemas import (
    ColisAssign,
    ColisCreate,
    ColisStatusUpdate,
    ColisUpdate,
)
from smartlogi.modules.colis.service import ColisService
from tests.unit.conftest import make_colis, make_user


def make_service():
    repo, historique = Mock(), Mock()
    service = ColisService(repo, historique, Mock(), Mock(), Mock(), Mock())
    return service, repo, historique


def payload(**extra):
    return ColisCreate(description="Livres", poids="1.5", ville_destination="Rabat", id_destinataire=uuid4(), **extra)


# ---------- creation ----------

def test_create_colis_writes_history(gestionnaire):
    service, repo, historique = make_service()
    colis = make_colis()
    repo.create.return_value = colis

    out = service.create(payload(id_client_expediteur=colis.id_client_expediteur), gestionnaire)

    assert out.statut == "créé"
    historique.append.assert_called_once_with(colis_id=colis.id, statut="créé", commentaire="Colis créé")


def test_client_creates_colis_for_himself_without_livreur():
    service, repo, _ = make_service()
    client = make_user(Role.CLIENT_EXPEDITEUR, id_client_expediteur=uuid4())
    repo.create.return_value = make_colis(id_client_expediteur=client.id_client_expediteur)

    service.create(payload(id_client_expediteur=uuid4(), id_livreur=uuid4()), client)

    sent = repo.create.call_args.args[0]
    assert sent.id_client_expediteur == client.id_client_expediteur
    assert sent.id_livreur is None


def test_gestionnaire_must_give_client(gestionnaire):
    service, repo, _ = make_service()
    with pytest.raises(ValidationError):
        service.create(payload(), gestionnaire)
    repo.create.assert_not_called()


def test_create_with_unknown_destinataire(gestionnaire):
    service, _, _ = make_service()
    service.destinataire_repository.get_by_id.return_value = None
    with pytest.raises(NotFoundError):
        service.create(payload(id_client_expediteur=uuid4()), gestionnaire)


# ---------- status transitions ----------

@pytest.mark.parametrize(
    "current,new",
    [("créé", "collecté"), ("collecté", "en stock"), ("en stock", "en transit"), ("en transit", "livré")],
)
def test_valid_transitions(gestionnaire, current, new):
    service, repo, historique = make_service()
    colis = make_colis(statut=current)
    repo.get_by_id.return_value = colis
    repo.set_status.return_value = make_colis(id=colis.id, statut=new)

    out = service.update_status(colis.id, ColisStatusUpdate(statut=new, commentaire="ok"), gestionnaire)

    assert out.statut == new
    historique.append.assert_called_once_with(colis_id=colis.id, statut=new, commentaire="ok")


@pytest.mark.parametrize("current,new", [("créé", "livré"), ("livré", "créé"), ("en stock", "collecté"), ("créé", "créé")])
def test_invalid_transitions(gestionnaire, current, new):
    service, repo, historique = make_service()
    repo.get_by_id.return_value = make_colis(statut=current)

    with pytest.raises(ValidationError):
        service.update_status(uuid4(), ColisStatusUpdate(statut=new), gestionnaire)
    repo.set_status.assert_not_called()
    historique.append.assert_not_called()


def test_livreur_cannot_update_colis_of_another_livreur():
    service, repo, _ = make_service()
    livreur = make_user(Role.LIVREUR, id_livreur=uuid4())
    repo.get_by_id.return_value = make_colis(id_livreur=uuid4())

    with pytest.raises(ForbiddenError):
        service.update_status(uuid4(), ColisStatusUpdate(statut="collecté"), livreur)


def test_update_status_unknown_colis(gestionnaire):
    service, repo, _ = make_service()
    repo.get_by_id.return_value = None
    with pytest.raises(NotFoundError):
        service.update_status(uuid4(), ColisStatusUpdate(statut="collecté"), gestionnaire)


# ---------- assignment ----------

def test_assign_livreur_writes_history():
    service, repo, historique = make_service()
    livreur_id = uuid4()
    colis = make_colis(id_livreur=livreur_id)
    repo.assign_livreur.return_value = colis

    out = service.assign_livreur(colis.id, ColisAssign(id_livreur=livreur_id))

    assert out.id_livreur == livreur_id
    assert historique.append.call_args.kwargs["commentaire"] == f"Colis assigné au livreur {livreur_id}"


def test_assign_unknown_livreur():
    service, repo, _ = make_service()
    service.livreur_repository.get_by_id.return_value = None
    with pytest.raises(NotFoundError):
        service.assign_livreur(uuid4(), ColisAssign(id_livreur=uuid4()))
    repo.assign_livreur.assert_not_called()


def test_assign_unknown_colis():
    service, repo, _ = make_service()
    repo.assign_livreur.return_value = None
    with pytest.raises(NotFoundError):
        service.assign_livreur(uuid4(), ColisAssign(id_livreur=uuid4()))


# ---------- read / ownership ----------

def test_client_cannot_read_colis_of_another_client():
    service, repo, _ = make_service()
    client = make_user(Role.CLIENT_EXPEDITEUR, id_client_expediteur=uuid4())
    repo.get_by_id.return_value = make_colis()

    with pytest.raises(ForbiddenError):
        service.get(uuid4(), client)


def test_get_unknown_colis(gestionnaire):
    service, repo, _ = make_service()
    repo.get_by_id.return_value = None
    with pytest.raises(NotFoundError):
        service.get(uuid4(), gestionnaire)


@pytest.mark.parametrize("role,field,filter_name", [
    (Role.LIVREUR, "id_livreur", "livreur_id"),
    (Role.CLIENT_EXPEDITEUR, "id_client_expediteur", "client_id"),
])
def test_list_is_scoped_to_own_colis(role, field, filter_name):
    service, repo, _ = make_service()
    user = make_user(role, **{field: uuid4()})
    repo.list.return_value = ([make_colis()], 1)

    _, total = service.list(user, livreur_id=None, client_id=None)

    assert total == 1
    assert repo.list.call_args.kwargs[filter_name] == getattr(user, field)


def test_gestionnaire_list_keeps_filters(gestionnaire):
    service, repo, _ = make_service()
    repo.list.return_value = ([], 0)
    service.list(gestionnaire, livreur_id=None, client_id=None)
    assert repo.list.call_args.kwargs == {"livreur_id": None, "client_id": None}


# ---------- public status ----------

def test_public_status_uses_last_history_date():
    service, repo, _ = make_service()
    last = datetime(2026, 3, 1, tzinfo=UTC)
    repo.get_by_id.return_value = make_colis(
        statut="en transit",
        historiques=[SimpleNamespace(date_changement=datetime(2026, 2, 1, tzinfo=UTC)), SimpleNamespace(date_changement=last)],
    )

    out = service.get_public_status(uuid4())

    assert out.model_dump() == {"statut": "en transit", "derniere_mise_a_jour": last, "ville_destination": "Rabat"}


def test_public_status_without_history_uses_creation_date():
    service, repo, _ = make_service()
    colis = make_colis()
    repo.get_by_id.return_value = colis
    assert service.get_public_status(uuid4()).derniere_mise_a_jour == colis.date_creation


# ---------- update / delete ----------

def test_update_and_delete(gestionnaire):
    service, repo, _ = make_service()
    repo.update.return_value = make_colis(description="Vêtements")
    assert service.update(uuid4(), ColisUpdate(description="Vêtements")).description == "Vêtements"

    repo.update.return_value = None
    with pytest.raises(NotFoundError):
        service.update(uuid4(), ColisUpdate(description="x"))

    repo.delete.return_value = False
    with pytest.raises(NotFoundError):
        service.delete(uuid4())
