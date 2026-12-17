from uuid import UUID

from fastapi import APIRouter, Depends, Query

from smartlogi.modules.colis.schemas import (
    ColisAssign,
    ColisCreate,
    ColisOut,
    ColisStatusUpdate,
    ColisUpdate,
)
from smartlogi.shared.pagination import PaginatedResponse

router = APIRouter(prefix="/colis", tags=["Colis"])


def get_service():
    from smartlogi.di import get_colis_service
    return get_colis_service


@router.post("", response_model=ColisOut, status_code=201)
def create_colis(payload: ColisCreate, service=Depends(get_service())):
    return service.create(payload)


@router.get("", response_model=PaginatedResponse[ColisOut])
def list_colis(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    sort_by: str = Query("id"),
    sort_order: str = Query("asc"),
    search: str | None = Query(None),
    statut: str | None = Query(None),
    zone_id: UUID | None = Query(None),
    ville: str | None = Query(None),
    priorite: str | None = Query(None),
    client_id: UUID | None = Query(None),
    destinataire_id: UUID | None = Query(None),
    livreur_id: UUID | None = Query(None),
    service=Depends(get_service()),
):
    items, total = service.list(
        limit=size,
        offset=(page - 1) * size,
        sort_by=sort_by,
        sort_order=sort_order,
        search=search,
        statut=statut,
        zone_id=zone_id,
        ville=ville,
        priorite=priorite,
        client_id=client_id,
        destinataire_id=destinataire_id,
        livreur_id=livreur_id,
    )
    pages = (total + size - 1) // size if size else 0
    return PaginatedResponse(items=items, total=total, page=page, size=size, pages=pages)


@router.get("/{colis_id}", response_model=ColisOut)
def get_colis(colis_id: UUID, service=Depends(get_service())):
    return service.get(colis_id)


@router.patch("/{colis_id}", response_model=ColisOut)
def update_colis(colis_id: UUID, payload: ColisUpdate, service=Depends(get_service())):
    return service.update(colis_id, payload)


@router.patch("/{colis_id}/statut", response_model=ColisOut)
def update_colis_status(colis_id: UUID, payload: ColisStatusUpdate, service=Depends(get_service())):
    return service.update_status(colis_id, payload)


@router.patch("/{colis_id}/assign", response_model=ColisOut)
def assign_colis(colis_id: UUID, payload: ColisAssign, service=Depends(get_service())):
    return service.assign_livreur(colis_id, payload)


@router.delete("/{colis_id}", status_code=204)
def delete_colis(colis_id: UUID, service=Depends(get_service())):
    service.delete(colis_id)
