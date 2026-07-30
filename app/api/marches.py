import uuid

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi import status as http_status

from app.api.deps import CurrentUser, MarcheServiceDep
from app.core.constants import Permission, Role, has_permission
from app.schemas.common import ApiResponse
from app.schemas.marche import MarcheCreate, MarcheResponse, MarcheUpdate

router = APIRouter(prefix="/marches", tags=["March\u00e9s"])


def _client_ip(request: Request) -> str:
    forwarded = request.headers.get("X-Forwarded-For", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else ""


def _check_permission(user, permission: Permission):
    if not has_permission(Role(user.role), permission):
        raise HTTPException(status_code=http_status.HTTP_403_FORBIDDEN, detail="Permission insuffisante")


@router.get("")
def list_marches(
    service: MarcheServiceDep,
    current_user: CurrentUser,
    request: Request,
    q: str | None = Query(None, description="Recherche textuelle"),
    page: int = Query(1, ge=1, description="Num\u00e9ro de page"),
    page_size: int = Query(50, ge=1, le=200, description="R\u00e9sultats par page"),
    sort_by: str = Query("created_at", description="Colonne de tri"),
    sort_order: str = Query("desc"),
):
    _check_permission(current_user, Permission.MARCHE_READ)
    result = service.list_paginated(q=q, page=page, page_size=page_size, sort_by=sort_by, sort_order=sort_order)
    result["items"] = [MarcheResponse.model_validate(item) for item in result["items"]]
    return ApiResponse(success=True, data=result)


@router.get("/{id}")
def get_marche(
    id: uuid.UUID,
    service: MarcheServiceDep,
    current_user: CurrentUser,
):
    _check_permission(current_user, Permission.MARCHE_READ)
    obj = service.get_by_id(id)
    return ApiResponse(success=True, data=MarcheResponse.model_validate(obj))


@router.post("", status_code=http_status.HTTP_201_CREATED)
def create_marche(
    body: MarcheCreate,
    service: MarcheServiceDep,
    request: Request,
    current_user: CurrentUser,
):
    _check_permission(current_user, Permission.MARCHE_CREATE)
    obj = service.create(body, username=current_user.username, user_id=current_user.id, ip=_client_ip(request))
    return ApiResponse(success=True, message="March\u00e9 cr\u00e9\u00e9 avec succ\u00e8s", data=MarcheResponse.model_validate(obj))


@router.put("/{id}")
def update_marche(
    id: uuid.UUID,
    body: MarcheUpdate,
    service: MarcheServiceDep,
    request: Request,
    current_user: CurrentUser,
):
    _check_permission(current_user, Permission.MARCHE_UPDATE)
    obj = service.update(id, body, username=current_user.username, user_id=current_user.id, ip=_client_ip(request))
    return ApiResponse(success=True, message="March\u00e9 modifi\u00e9 avec succ\u00e8s", data=MarcheResponse.model_validate(obj))


@router.delete("/{id}")
def delete_marche(
    id: uuid.UUID,
    service: MarcheServiceDep,
    request: Request,
    current_user: CurrentUser,
):
    _check_permission(current_user, Permission.MARCHE_DELETE)
    result = service.delete(id, username=current_user.username, user_id=current_user.id, ip=_client_ip(request))
    return ApiResponse(success=True, message=result["message"])
