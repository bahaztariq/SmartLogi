from smartlogi.modules.livreurs.models import LivreurModel
from smartlogi.modules.livreurs.schemas import LivreurOut, LivreurUpdate


def to_out(model: LivreurModel) -> LivreurOut:
    return LivreurOut.model_validate(model)


def apply_update(model: LivreurModel, payload: LivreurUpdate) -> LivreurModel:
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(model, field, value)
    return model
