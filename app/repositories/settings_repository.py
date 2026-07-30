from typing import Optional

from sqlalchemy.orm import Session

from app.models.settings import Setting
from app.repositories.base import BaseRepository
from app.schemas.ordre_service import SettingCreate, SettingUpdate


class SettingRepository(BaseRepository[Setting, SettingCreate, SettingUpdate]):
    def __init__(self, db: Session):
        super().__init__(Setting, db)

    def get_by_key(self, key: str) -> Optional[Setting]:
        return self.db.query(Setting).filter(Setting.key == key).first()

    def get_value(self, key: str, default: str = "") -> str:
        obj = self.get_by_key(key)
        return obj.value if obj else default
