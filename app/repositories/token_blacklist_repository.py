from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.token_blacklist import TokenBlacklist
from app.repositories.base import BaseRepository


class TokenBlacklistRepository(BaseRepository[TokenBlacklist, None, None]):
    def __init__(self, db: Session):
        super().__init__(TokenBlacklist, db)

    def is_blacklisted(self, jti: str) -> bool:
        return self.db.query(TokenBlacklist).filter(
            TokenBlacklist.jti == jti
        ).first() is not None

    def revoke(self, jti: str, token_type: str = "access", expires_at: datetime | None = None):
        entry = TokenBlacklist(
            jti=jti,
            token_type=token_type,
            expires_at=expires_at or datetime.now(timezone.utc),
        )
        self.db.add(entry)

    def clean_expired(self):
        self.db.query(TokenBlacklist).filter(
            TokenBlacklist.expires_at < datetime.now(timezone.utc)
        ).delete()
