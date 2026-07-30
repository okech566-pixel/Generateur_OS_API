from fastapi import APIRouter, Depends
from starlette.requests import Request

from app.api.deps import AuthServiceDep, CurrentUser
from app.auth.jwt import get_current_user
from app.models.user import User
from app.schemas.user import (
    LoginRequest,
    LogoutRequest,
    RefreshRequest,
    TokenResponse,
    UserMeResponse,
)

router = APIRouter(prefix="/auth", tags=["Authentification"])


def _extract_token(request: Request) -> str:
    auth = request.headers.get("Authorization", "")
    parts = auth.split(" ", 1) if " " in auth else ("", "")
    return parts[1] if len(parts) > 1 and parts[0].lower() == "bearer" else ""


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, auth: AuthServiceDep):
    return auth.authenticate(body.username, body.password)


@router.post("/refresh", response_model=TokenResponse)
def refresh(body: RefreshRequest, auth: AuthServiceDep):
    return auth.refresh(body.refresh_token)


@router.post("/logout")
def logout(
    body: LogoutRequest,
    request: Request,
    auth: AuthServiceDep,
    current_user: User = Depends(get_current_user),
):
    access_token = _extract_token(request)
    auth.logout(access_token, body.refresh_token)
    return {"message": "D\u00e9connexion r\u00e9ussie"}


@router.get("/me", response_model=UserMeResponse)
def me(current_user: CurrentUser, auth: AuthServiceDep):
    return auth.get_me(current_user)
