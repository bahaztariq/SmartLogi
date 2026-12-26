from uuid import UUID

from fastapi import APIRouter, Depends, Query

from smartlogi.modules.auth.models import Role
from smartlogi.modules.auth.security import require_roles
from smartlogi.modules.destinataires.schemas import (
    DestinataireCreate,
    DestinataireOut,
    DestinataireUpdate,
)
from smartlogi.shared.pagination import PaginatedResponse

router = APIRouter(prefix="/destinataires", tags=["Destinataires"])
gestionnaire = require_roles(Role.GESTIONNAIRE)


def get_service():
    from smartlogi.di import get_destinataire_service
    return get_destinataire_service


# a client expediteur also creates the destinataire of his colis
@router.post(
    "",
    response_model=DestinataireOut,
    status_code=201,
    dependencies=[Depends(require_roles(Role.GESTIONNAIRE, Role.CLIENT_EXPEDITEUR))],
)
def create_destinataire(payload: DestinataireCreate, service=Depends(get_service())):
    return service.create(payload)


@router.get("", response_model=PaginatedResponse[DestinataireOut], dependencies=[Depends(gestionnaire)])
def list_destinataires(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    sort_by: str = Query("id"),
    sort_order: str = Query("asc"),
    search: str | None = Query(None),
    service=Depends(get_service()),
):
    items, total = service.list(limit=size, offset=(page - 1) * size, sort_by=sort_by, sort_order=sort_order, search=search)
    pages = (total + size - 1) // size if size else 0
    return PaginatedResponse(items=items, total=total, page=page, size=size, pages=pages)


@router.get("/{destinataire_id}", response_model=DestinataireOut, dependencies=[Depends(gestionnaire)])
def get_destinataire(destinataire_id: UUID, service=Depends(get_service())):
    return service.get(destinataire_id)


@router.patch("/{destinataire_id}", response_model=DestinataireOut, dependencies=[Depends(gestionnaire)])
def update_destinataire(destinataire_id: UUID, payload: DestinataireUpdate, service=Depends(get_service())):
    return service.update(destinataire_id, payload)


@router.delete("/{destinataire_id}", status_code=204, dependencies=[Depends(gestionnaire)])
def delete_destinataire(destinataire_id: UUID, service=Depends(get_service())):
    service.delete(destinataire_id)
