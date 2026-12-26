from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import pytest

from smartlogi.core.exceptions import NotFoundError
from smartlogi.modules.historique_livraison.service import HistoriqueService


def test_list_history_of_colis():
    repo, colis_repo = Mock(), Mock()
    colis_id = uuid4()
    entry = SimpleNamespace(id=uuid4(), id_colis=colis_id, statut="créé", commentaire=None, date_changement=datetime.now(UTC))
    repo.list_by_colis.return_value = ([entry], 1)
    service = HistoriqueService(repo, colis_repo)

    items, total = service.list_by_colis(colis_id, limit=10, offset=0)

    assert total == 1
    assert items[0].statut == "créé"


def test_list_history_unknown_colis():
    colis_repo = Mock()
    colis_repo.get_by_id.return_value = None
    with pytest.raises(NotFoundError):
        HistoriqueService(Mock(), colis_repo).list_by_colis(uuid4(), limit=10, offset=0)


def test_append_history():
    repo = Mock()
    colis_id = uuid4()
    HistoriqueService(repo, Mock()).append(colis_id=colis_id, statut="livré", commentaire="ok")
    repo.append.assert_called_once_with(colis_id=colis_id, statut="livré", commentaire="ok")
