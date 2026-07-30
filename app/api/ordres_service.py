import uuid

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi import status as http_status

from app.api.deps import CurrentUser, OrdreServiceServiceDep
from app.core.constants import Permission, Role, has_permission
from app.schemas.common import ApiResponse
from app.schemas.ordre_service import OrdreServiceCreate, OrdreServiceResponse, OrdreServiceUpdate

router = APIRouter(prefix="/ordres-service", tags=["Ordres de service"])


def _client_ip(request: Request) -> str:
    forwarded = request.headers.get("X-Forwarded-For", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else ""


def _check_permission(user, permission: Permission):
    if not has_permission(Role(user.role), permission):
        raise HTTPException(status_code=http_status.HTTP_403_FORBIDDEN, detail="Permission insuffisante")


@router.get("")
def list_ordres_service(
    service: OrdreServiceServiceDep,
    current_user: CurrentUser,
    request: Request,
    q: str | None = Query(None, description="Recherche textuelle"),
    type_os: str | None = Query(None, description="Filtrer par type d'OS"),
    marche_id: uuid.UUID | None = Query(None, description="Filtrer par march\u00e9"),
    page: int = Query(1, ge=1, description="Num\u00e9ro de page"),
    page_size: int = Query(50, ge=1, le=200, description="R\u00e9sultats par page"),
    sort_by: str = Query("created_at", description="Colonne de tri"),
    sort_order: str = Query("desc"),
):
    _check_permission(current_user, Permission.OS_READ)
    result = service.list_paginated(
        q=q, type_os=type_os, marche_id=marche_id,
        page=page, page_size=page_size, sort_by=sort_by, sort_order=sort_order,
    )
    result["items"] = [OrdreServiceResponse.model_validate(item) for item in result["items"]]
    return ApiResponse(success=True, data=result)


@router.get("/stats")
def get_os_stats(
    service: OrdreServiceServiceDep,
    current_user: CurrentUser,
):
    _check_permission(current_user, Permission.OS_READ)
    return ApiResponse(success=True, data=service.get_stats())


@router.get("/recent")
def get_recent_os(
    service: OrdreServiceServiceDep,
    current_user: CurrentUser,
    limit: int = Query(10, ge=1, le=100),
):
    _check_permission(current_user, Permission.OS_READ)
    items = service.get_recent(limit)
    return ApiResponse(success=True, data=[OrdreServiceResponse.model_validate(o) for o in items])


@router.get("/{id}")
def get_ordre_service(
    id: uuid.UUID,
    service: OrdreServiceServiceDep,
    current_user: CurrentUser,
):
    _check_permission(current_user, Permission.OS_READ)
    obj = service.get_by_id(id)
    return ApiResponse(success=True, data=OrdreServiceResponse.model_validate(obj))


@router.post("", status_code=http_status.HTTP_201_CREATED)
def create_ordre_service(
    body: OrdreServiceCreate,
    service: OrdreServiceServiceDep,
    request: Request,
    current_user: CurrentUser,
):
    _check_permission(current_user, Permission.OS_CREATE)
    obj = service.create(body, username=current_user.username, user_id=current_user.id, ip=_client_ip(request))
    return ApiResponse(success=True, message="Ordre de service cr\u00e9\u00e9 avec succ\u00e8s", data=OrdreServiceResponse.model_validate(obj))


@router.put("/{id}")
def update_ordre_service(
    id: uuid.UUID,
    body: OrdreServiceUpdate,
    service: OrdreServiceServiceDep,
    request: Request,
    current_user: CurrentUser,
):
    _check_permission(current_user, Permission.OS_UPDATE)
    obj = service.update(id, body, username=current_user.username, user_id=current_user.id, ip=_client_ip(request))
    return ApiResponse(success=True, message="Ordre de service modifi\u00e9 avec succ\u00e8s", data=OrdreServiceResponse.model_validate(obj))


@router.delete("/{id}")
def delete_ordre_service(
    id: uuid.UUID,
    service: OrdreServiceServiceDep,
    request: Request,
    current_user: CurrentUser,
):
    _check_permission(current_user, Permission.OS_DELETE)
    result = service.delete(id, username=current_user.username, user_id=current_user.id, ip=_client_ip(request))
    return ApiResponse(success=True, message=result["message"])
