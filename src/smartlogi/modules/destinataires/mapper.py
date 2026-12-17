from smartlogi.modules.destinataires.models import DestinataireModel
from smartlogi.modules.destinataires.schemas import DestinataireCreate, DestinataireOut, DestinataireUpdate


def to_out(model: DestinataireModel) -> DestinataireOut:
    return DestinataireOut.model_validate(model)


def apply_update(model: DestinataireModel, payload: DestinataireUpdate) -> DestinataireModel:
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(model, field, value)
    return model
