from uuid import UUID

from fastapi import APIRouter, Depends, Query

from smartlogi.modules.auth.models import Role
from smartlogi.modules.auth.security import require_roles
from smartlogi.modules.clients_expediteurs.schemas import (
    ClientExpediteurCreate,
    ClientExpediteurOut,
    ClientExpediteurUpdate,
)
from smartlogi.shared.pagination import PaginatedResponse

router = APIRouter(prefix="/clients-expediteurs", tags=["Clients expéditeurs"], dependencies=[Depends(require_roles(Role.GESTIONNAIRE))])


def get_service():
    from smartlogi.di import get_client_expediteur_service
    return get_client_expediteur_service


@router.post("", response_model=ClientExpediteurOut, status_code=201)
def create_client(payload: ClientExpediteurCreate, service=Depends(get_service())):
    return service.create(payload)


@router.get("", response_model=PaginatedResponse[ClientExpediteurOut])
def list_clients(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    sort_by: str = Query("id"),
    sort_order: str = Query("asc"),
    search: str | None = Query(None),
    service=Depends(get_service()),
):
    items, total = service.list(
        limit=size, offset=(page - 1) * size, sort_by=sort_by, sort_order=sort_order, search=search
    )
    pages = (total + size - 1) // size if size else 0
    return PaginatedResponse(items=items, total=total, page=page, size=size, pages=pages)


@router.get("/{client_id}", response_model=ClientExpediteurOut)
def get_client(client_id: UUID, service=Depends(get_service())):
    return service.get(client_id)


@router.patch("/{client_id}", response_model=ClientExpediteurOut)
def update_client(client_id: UUID, payload: ClientExpediteurUpdate, service=Depends(get_service())):
    return service.update(client_id, payload)


@router.delete("/{client_id}", status_code=204)
def delete_client(client_id: UUID, service=Depends(get_service())):
    service.delete(client_id)
