from datetime import datetime, timezone

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.database.session import get_db
from app.models.user import User
from app.repositories.token_blacklist_repository import TokenBlacklistRepository
from app.repositories.user_repository import UserRepository


class AuthService:
    def __init__(self, db: Session):
        self.repo = UserRepository(db)
        self.blacklist_repo = TokenBlacklistRepository(db)

    def authenticate(self, username: str, password: str) -> dict:
        user = self.repo.get_by_username(username)
        if not user or not verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Identifiants incorrects",
            )
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Compte d\u00e9sactiv\u00e9",
            )
        access = create_access_token(data={"sub": user.username, "role": user.role})
        refresh = create_refresh_token(data={"sub": user.username, "role": user.role, "type": "refresh"})
        return {
            "access_token": access,
            "refresh_token": refresh,
            "token_type": "bearer",
        }

    def refresh(self, refresh_token: str) -> dict:
        payload = decode_token(refresh_token)
        if payload is None:
            raise HTTPException(status_code=401, detail="Token invalide ou expir\u00e9")
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Type de token invalide")
        jti = payload.get("jti")
        if jti and self.blacklist_repo.is_blacklisted(jti):
            raise HTTPException(status_code=401, detail="Token r\u00e9voqu\u00e9")
        username = payload.get("sub")
        if not username:
            raise HTTPException(status_code=401, detail="Token invalide")
        user = self.repo.get_by_username(username)
        if not user or not user.is_active:
            raise HTTPException(status_code=401, detail="Utilisateur introuvable ou inactif")
        if jti:
            exp = payload.get("exp")
            exp_dt = datetime.fromtimestamp(exp, tz=timezone.utc) if exp else None
            self.blacklist_repo.revoke(jti, "refresh", exp_dt)
        new_access = create_access_token(data={"sub": user.username, "role": user.role})
        new_refresh = create_refresh_token(data={"sub": user.username, "role": user.role, "type": "refresh"})
        return {
            "access_token": new_access,
            "refresh_token": new_refresh,
            "token_type": "bearer",
        }

    def logout(self, access_token: str, refresh_token: str | None = None):
        payload = decode_token(access_token)
        if payload:
            jti = payload.get("jti")
            exp = payload.get("exp")
            exp_dt = datetime.fromtimestamp(exp, tz=timezone.utc) if exp else None
            if jti:
                self.blacklist_repo.revoke(jti, "access", exp_dt)
        if refresh_token:
            payload = decode_token(refresh_token)
            if payload:
                jti = payload.get("jti")
                exp = payload.get("exp")
                exp_dt = datetime.fromtimestamp(exp, tz=timezone.utc) if exp else None
                if jti:
                    self.blacklist_repo.revoke(jti, "refresh", exp_dt)

    def get_me(self, user: User) -> User:
        return user

    def create_user(self, username: str, password: str, **kwargs):
        existing = self.repo.get_by_username(username)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Nom d'utilisateur d\u00e9j\u00e0 pris",
            )
        user = User(
            username=username,
            hashed_password=hash_password(password),
            **{k: v for k, v in kwargs.items() if v},
        )
        self.repo.db.add(user)
        self.repo.db.flush()
        self.repo.db.refresh(user)
        return user
