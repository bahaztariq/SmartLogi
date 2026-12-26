from smartlogi.modules.auth.models import UserModel
from smartlogi.modules.auth.schemas import UserOut


def to_out(model: UserModel) -> UserOut:
    return UserOut.model_validate(model)
