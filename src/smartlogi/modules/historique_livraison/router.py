from uuid import UUID

from fastapi import APIRouter, Depends, Query

from smartlogi.modules.auth.models import Role
from smartlogi.modules.auth.security import require_roles
from smartlogi.modules.historique_livraison.schemas import HistoriqueOut
from smartlogi.shared.pagination import PaginatedResponse

router = APIRouter(prefix="/historique", tags=["Historique livraison"], dependencies=[Depends(require_roles(Role.GESTIONNAIRE))])


def get_service():
    from smartlogi.di import get_historique_service
    return get_historique_service


@router.get("/colis/{colis_id}", response_model=PaginatedResponse[HistoriqueOut])
def list_historique_for_colis(
    colis_id: UUID,
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=200),
    service=Depends(get_service()),
):
    items, total = service.list_by_colis(colis_id, limit=size, offset=(page - 1) * size)
    pages = (total + size - 1) // size if size else 0
    return PaginatedResponse(items=items, total=total, page=page, size=size, pages=pages)
