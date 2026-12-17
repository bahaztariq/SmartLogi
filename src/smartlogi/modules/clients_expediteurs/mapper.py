from smartlogi.modules.clients_expediteurs.models import ClientExpediteurModel
from smartlogi.modules.clients_expediteurs.schemas import (
    ClientExpediteurCreate,
    ClientExpediteurOut,
    ClientExpediteurUpdate,
)


def to_out(model: ClientExpediteurModel) -> ClientExpediteurOut:
    return ClientExpediteurOut.model_validate(model)


def to_model(payload: ClientExpediteurCreate) -> ClientExpediteurModel:
    return ClientExpediteurModel(**payload.model_dump())


def apply_update(model: ClientExpediteurModel, payload: ClientExpediteurUpdate) -> ClientExpediteurModel:
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(model, field, value)
    return model
