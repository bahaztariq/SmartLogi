from uuid import UUID

from fastapi import APIRouter, Depends, Query

from smartlogi.modules.auth.models import Role
from smartlogi.modules.auth.security import require_roles
from smartlogi.modules.zones.schemas import ZoneCreate, ZoneOut, ZoneUpdate
from smartlogi.shared.pagination import PaginatedResponse

router = APIRouter(prefix="/zones", tags=["Zones"], dependencies=[Depends(require_roles(Role.GESTIONNAIRE))])


def get_service():
    from smartlogi.di import get_zone_service
    return get_zone_service


@router.post("", response_model=ZoneOut, status_code=201)
def create_zone(payload: ZoneCreate, service=Depends(get_service())):
    return service.create_zone(payload)


@router.get("", response_model=PaginatedResponse[ZoneOut])
def list_zones(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    sort_by: str = Query("id"),
    sort_order: str = Query("asc"),
    service=Depends(get_service()),
):
    items, total = service.list_zones(
        limit=size,
        offset=(page - 1) * size,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    pages = (total + size - 1) // size if size else 0
    return PaginatedResponse(items=items, total=total, page=page, size=size, pages=pages)


@router.get("/{zone_id}", response_model=ZoneOut)
def get_zone(zone_id: UUID, service=Depends(get_service())):
    return service.get_zone(zone_id)


@router.patch("/{zone_id}", response_model=ZoneOut)
def update_zone(zone_id: UUID, payload: ZoneUpdate, service=Depends(get_service())):
    return service.update_zone(zone_id, payload)


@router.delete("/{zone_id}", status_code=204)
def delete_zone(zone_id: UUID, service=Depends(get_service())):
    service.delete_zone(zone_id)
