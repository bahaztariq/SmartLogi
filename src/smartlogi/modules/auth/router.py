from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from smartlogi.modules.auth.mapper import to_out
from smartlogi.modules.auth.models import Role, UserModel
from smartlogi.modules.auth.schemas import (
    LivreurAccountCreate,
    RegisterRequest,
    TokenResponse,
    UserOut,
)
from smartlogi.modules.auth.security import get_current_user, require_roles

router = APIRouter(prefix="/auth", tags=["Authentication"])


def get_service():
    from smartlogi.di import get_auth_service
    return get_auth_service


@router.post("/register", response_model=UserOut, status_code=201)
def register(payload: RegisterRequest, service=Depends(get_service())):
    return service.register(payload)


@router.post("/login", response_model=TokenResponse)
def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], service=Depends(get_service())):
    # OAuth2 form: "username" is the email
    return service.login(form_data.username, form_data.password)


@router.get("/me", response_model=UserOut)
def me(user: Annotated[UserModel, Depends(get_current_user)]):
    return to_out(user)


@router.post(
    "/livreurs",
    response_model=UserOut,
    status_code=201,
    dependencies=[Depends(require_roles(Role.GESTIONNAIRE))],
)
def create_livreur_account(payload: LivreurAccountCreate, service=Depends(get_service())):
    return service.create_livreur_account(payload)
