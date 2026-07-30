import uuid

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.activity_log_repository import ActivityLogRepository
from app.repositories.marche_repository import MarcheRepository
from app.schemas.marche import MarcheCreate, MarcheUpdate


class MarcheService:
    def __init__(self, db: Session):
        self.repo = MarcheRepository(db)
        self.logger = ActivityLogRepository(db)

    def _log(
        self,
        action: str,
        resource_id: str,
        details: str = "",
        username: str = "",
        user_id: uuid.UUID | None = None,
        ip: str = "",
    ):
        self.logger.log(
            action=action,
            username=username,
            user_id=user_id,
            resource_type="marche",
            resource_id=resource_id,
            details=details,
            ip_address=ip,
        )

    def list_paginated(
        self,
        q: str | None = None,
        page: int = 1,
        page_size: int = 50,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ):
        items, total = self.repo.search_paginated(
            q=q, page=page, page_size=page_size, sort_by=sort_by, sort_order=sort_order
        )
        pages = max(1, (total + page_size - 1) // page_size)
        return {"items": items, "total": total, "page": page, "page_size": page_size, "pages": pages}

    def get_by_id(self, id: uuid.UUID):
        obj = self.repo.get(id)
        if not obj:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="March\u00e9 introuvable")
        return obj

    def create(
        self,
        data: MarcheCreate,
        username: str = "",
        user_id: uuid.UUID | None = None,
        ip: str = "",
    ):
        existing = self.repo.get_by_numero(data.numero_marche)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Le march\u00e9 {data.numero_marche} existe d\u00e9j\u00e0",
            )
        obj = self.repo.create(data)
        self._log("create", str(obj.id), f"March\u00e9 {data.numero_marche} cr\u00e9\u00e9", username, user_id, ip)
        return obj

    def update(
        self,
        id: uuid.UUID,
        data: MarcheUpdate,
        username: str = "",
        user_id: uuid.UUID | None = None,
        ip: str = "",
    ):
        obj = self.repo.get(id)
        if not obj:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="March\u00e9 introuvable")
        if data.numero_marche is not None and data.numero_marche != obj.numero_marche:
            existing = self.repo.get_by_numero(data.numero_marche)
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Le num\u00e9ro {data.numero_marche} est d\u00e9j\u00e0 utilis\u00e9",
                )
        updated = self.repo.update(id, data)
        self._log("update", str(id), f"March\u00e9 {updated.numero_marche} modifi\u00e9", username, user_id, ip)
        return updated

    def delete(
        self,
        id: uuid.UUID,
        username: str = "",
        user_id: uuid.UUID | None = None,
        ip: str = "",
    ):
        obj = self.repo.get(id)
        if not obj:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="March\u00e9 introuvable")
        self.repo.delete(id)
        self._log("delete", str(id), f"March\u00e9 {obj.numero_marche} supprim\u00e9", username, user_id, ip)
        return {"message": "March\u00e9 supprim\u00e9 avec succ\u00e8s"}
