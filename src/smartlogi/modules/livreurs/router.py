from uuid import UUID

from fastapi import APIRouter, Depends, Query

from smartlogi.modules.auth.models import Role
from smartlogi.modules.auth.security import require_roles
from smartlogi.modules.livreurs.schemas import LivreurCreate, LivreurOut, LivreurUpdate
from smartlogi.shared.pagination import PaginatedResponse

router = APIRouter(prefix="/livreurs", tags=["Livreurs"], dependencies=[Depends(require_roles(Role.GESTIONNAIRE))])


def get_service():
    from smartlogi.di import get_livreur_service
    return get_livreur_service


@router.post("", response_model=LivreurOut, status_code=201)
def create_livreur(payload: LivreurCreate, service=Depends(get_service())):
    return service.create(payload)


@router.get("", response_model=PaginatedResponse[LivreurOut])
def list_livreurs(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    sort_by: str = Query("id"),
    sort_order: str = Query("asc"),
    search: str | None = Query(None),
    zone_id: UUID | None = Query(None),
    service=Depends(get_service()),
):
    items, total = service.list(limit=size, offset=(page - 1) * size, sort_by=sort_by, sort_order=sort_order, search=search, zone_id=zone_id)
    pages = (total + size - 1) // size if size else 0
    return PaginatedResponse(items=items, total=total, page=page, size=size, pages=pages)


@router.get("/{livreur_id}", response_model=LivreurOut)
def get_livreur(livreur_id: UUID, service=Depends(get_service())):
    return service.get(livreur_id)


@router.patch("/{livreur_id}", response_model=LivreurOut)
def update_livreur(livreur_id: UUID, payload: LivreurUpdate, service=Depends(get_service())):
    return service.update(livreur_id, payload)


@router.delete("/{livreur_id}", status_code=204)
def delete_livreur(livreur_id: UUID, service=Depends(get_service())):
    service.delete(livreur_id)
