import uuid
from typing import Optional

from sqlalchemy.orm import Session

from app.models.activity_log import ActivityLog
from app.repositories.base import BaseRepository


class ActivityLogRepository(BaseRepository[ActivityLog, None, None]):
    def __init__(self, db: Session):
        super().__init__(ActivityLog, db)

    def log(
        self,
        action: str,
        username: str = "",
        user_id: uuid.UUID | None = None,
        resource_type: str = "",
        resource_id: str = "",
        details: str = "",
        ip_address: str = "",
    ) -> ActivityLog:
        entry = ActivityLog(
            user_id=user_id,
            username=username,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details,
            ip_address=ip_address,
        )
        self.db.add(entry)
        self.db.flush()
        return entry
