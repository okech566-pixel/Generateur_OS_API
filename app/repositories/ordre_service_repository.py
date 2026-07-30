from sqlalchemy.orm import Session

from app.models.ordre_service import OrdreService
from app.repositories.base import BaseRepository
from app.schemas.ordre_service import OrdreServiceCreate, OrdreServiceUpdate


class OrdreServiceRepository(BaseRepository[OrdreService, OrdreServiceCreate, OrdreServiceUpdate]):
    search_fields = ["num_os", "type_os", "num_marche", "objet_marche", "societe", "gerant"]

    def __init__(self, db: Session):
        super().__init__(OrdreService, db)

    def check_duplicate(self, num_marche: str, num_os: str) -> bool:
        return self.db.query(OrdreService).filter(
            OrdreService.num_marche == num_marche,
            OrdreService.num_os == num_os,
        ).first() is not None

    def get_stats(self) -> dict:
        from sqlalchemy import func

        rows = self.db.query(
            OrdreService.type_os, func.count(OrdreService.id)
        ).group_by(OrdreService.type_os).all()
        return {row[0]: row[1] for row in rows}

    def get_recent(self, limit: int = 10):
        return self.db.query(OrdreService).order_by(
            OrdreService.created_at.desc()
        ).limit(limit).all()
