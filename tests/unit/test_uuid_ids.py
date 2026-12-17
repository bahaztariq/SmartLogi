from uuid import UUID, uuid4

from sqlalchemy import Uuid

from smartlogi.modules.chatbot.models import ChatModel
from smartlogi.modules.clients_expediteurs.models import ClientExpediteurModel
from smartlogi.modules.colis.models import ColisModel
from smartlogi.modules.destinataires.models import DestinataireModel
from smartlogi.modules.historique_livraison.models import HistoriqueLivraisonModel
from smartlogi.modules.livreurs.models import LivreurModel
from smartlogi.modules.zones.models import ZoneModel


def test_entity_primary_keys_generate_uuids() -> None:
    models = (
        ChatModel,
        ClientExpediteurModel,
        ColisModel,
        DestinataireModel,
        HistoriqueLivraisonModel,
        LivreurModel,
        ZoneModel,
    )

    for model in models:
        primary_key = model.__table__.c.id
        assert isinstance(primary_key.type, Uuid)
        assert isinstance(primary_key.default.arg(None), UUID)


def test_entity_foreign_keys_use_uuid_columns() -> None:
    models = (ColisModel, HistoriqueLivraisonModel, LivreurModel)

    for model in models:
        foreign_keys = [column for column in model.__table__.columns if column.foreign_keys]
        assert foreign_keys
        assert all(isinstance(column.type, Uuid) for column in foreign_keys)


def test_colis_input_parses_uuid_references() -> None:
    from smartlogi.modules.colis.schemas import ColisCreate

    client_id = uuid4()
    destinataire_id = uuid4()
    payload = ColisCreate(
        description="Books",
        poids="1.25",
        ville_destination="Rabat",
        id_client_expediteur=str(client_id),
        id_destinataire=str(destinataire_id),
    )

    assert payload.id_client_expediteur == client_id
    assert payload.id_destinataire == destinataire_id
