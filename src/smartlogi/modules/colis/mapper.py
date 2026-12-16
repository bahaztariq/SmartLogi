from smartlogi.modules.colis.models import ColisModel
from smartlogi.modules.colis.schemas import ColisOut, ColisUpdate


def to_out(model: ColisModel) -> ColisOut:
    return ColisOut.model_validate(model)


def apply_update(model: ColisModel, payload: ColisUpdate) -> ColisModel:
    data = payload.model_dump(exclude_unset=True)
    for field, value in data.items():
        if hasattr(value, "value"):
            value = value.value
        setattr(model, field, value)
    return model
