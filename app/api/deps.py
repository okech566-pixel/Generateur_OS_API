from typing import Annotated

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth.jwt import get_current_user
from app.core.constants import Permission, Role, has_permission
from app.database.session import get_db
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService
from app.services.marche_service import MarcheService
from app.services.ordre_service_service import OrdreServiceService

SessionDep = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]


def get_auth_service(db: SessionDep) -> AuthService:
    return AuthService(db)


def get_marche_service(db: SessionDep) -> MarcheService:
    return MarcheService(db)


def get_ordre_service_service(db: SessionDep) -> OrdreServiceService:
    return OrdreServiceService(db)


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
MarcheServiceDep = Annotated[MarcheService, Depends(get_marche_service)]
OrdreServiceServiceDep = Annotated[OrdreServiceService, Depends(get_ordre_service_service)]


def require_permission(permission: Permission):
    def checker(current_user: CurrentUser = None) -> None:
        if not has_permission(Role(current_user.role), permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission insuffisante",
            )
        return None
    return Depends(checker)


def require_role(min_role: Role):
    def checker(current_user: CurrentUser = None) -> None:
        from app.core.constants import ROLE_HIERARCHY
        if ROLE_HIERARCHY.get(Role(current_user.role), 0) < ROLE_HIERARCHY.get(min_role, 0):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="R\u00f4le insuffisant",
            )
        return None
    return Depends(checker)
