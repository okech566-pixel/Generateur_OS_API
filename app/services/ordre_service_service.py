import uuid

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.activity_log_repository import ActivityLogRepository
from app.repositories.ordre_service_repository import OrdreServiceRepository
from app.schemas.ordre_service import OrdreServiceCreate, OrdreServiceUpdate


class OrdreServiceService:
    def __init__(self, db: Session):
        self.repo = OrdreServiceRepository(db)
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
            resource_type="ordre_service",
            resource_id=resource_id,
            details=details,
            ip_address=ip,
        )

    def list_paginated(
        self,
        q: str | None = None,
        type_os: str | None = None,
        marche_id: uuid.UUID | None = None,
        page: int = 1,
        page_size: int = 50,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ):
        filters = {}
        if type_os is not None:
            filters["type_os"] = type_os
        if marche_id is not None:
            filters["marche_id"] = marche_id

        items, total = self.repo.search_paginated(
            q=q, filters=filters, page=page, page_size=page_size, sort_by=sort_by, sort_order=sort_order
        )
        pages = max(1, (total + page_size - 1) // page_size)
        return {"items": items, "total": total, "page": page, "page_size": page_size, "pages": pages}

    def get_by_id(self, id: uuid.UUID):
        obj = self.repo.get(id)
        if not obj:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ordre de service introuvable")
        return obj

    def create(
        self,
        data: OrdreServiceCreate,
        username: str = "",
        user_id: uuid.UUID | None = None,
        ip: str = "",
    ):
        dup = self.repo.check_duplicate(data.num_marche or "", data.num_os)
        if dup:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"L'OS n\u00b0{data.num_os} existe d\u00e9j\u00e0 pour ce march\u00e9",
            )
        obj = self.repo.create(data)
        self._log("create", str(obj.id), f"OS n\u00b0{data.num_os} cr\u00e9\u00e9", username, user_id, ip)
        return obj

    def update(
        self,
        id: uuid.UUID,
        data: OrdreServiceUpdate,
        username: str = "",
        user_id: uuid.UUID | None = None,
        ip: str = "",
    ):
        obj = self.repo.get(id)
        if not obj:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ordre de service introuvable")
        if data.num_os is not None and data.num_os != obj.num_os:
            dup = self.repo.check_duplicate(
                data.num_marche or obj.num_marche or "", data.num_os
            )
            if dup:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"L'OS n\u00b0{data.num_os} existe d\u00e9j\u00e0 pour ce march\u00e9",
                )
        updated = self.repo.update(id, data)
        self._log("update", str(id), f"OS n\u00b0{updated.num_os} modifi\u00e9", username, user_id, ip)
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
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ordre de service introuvable")
        self.repo.delete(id)
        self._log("delete", str(id), f"OS n\u00b0{obj.num_os} supprim\u00e9", username, user_id, ip)
        return {"message": "Ordre de service supprim\u00e9 avec succ\u00e8s"}

    def get_stats(self) -> dict:
        total = self.repo.count()
        by_type = self.repo.get_stats()
        return {
            "total": total,
            "commencement": by_type.get("Commencement", 0),
            "reprise": by_type.get("Reprise", 0),
            "arret": by_type.get("Arr\u00eat", 0),
        }

    def get_recent(self, limit: int = 10):
        return self.repo.get_recent(limit)
