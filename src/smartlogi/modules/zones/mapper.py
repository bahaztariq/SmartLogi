from smartlogi.modules.zones.models import ZoneModel
from smartlogi.modules.zones.schemas import ZoneCreate, ZoneOut, ZoneUpdate


def zone_model_to_out(model: ZoneModel) -> ZoneOut:
    return ZoneOut.model_validate(model)


def zone_create_to_model(payload: ZoneCreate) -> ZoneModel:
    return ZoneModel(nom=payload.nom, code_postal=payload.code_postal)


def apply_zone_update(model: ZoneModel, payload: ZoneUpdate) -> ZoneModel:
    if payload.nom is not None:
        model.nom = payload.nom
    if payload.code_postal is not None:
        model.code_postal = payload.code_postal
    return model
