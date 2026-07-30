import uuid
from typing import Generic, List, Optional, Type, TypeVar

from pydantic import BaseModel
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.database.base import Base

ModelType = TypeVar("ModelType", bound=Base)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class BaseRepository(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    search_fields: list[str] = []

    def __init__(self, model: Type[ModelType], db: Session):
        self.model = model
        self.db = db

    def get(self, id: uuid.UUID) -> Optional[ModelType]:
        return self.db.query(self.model).filter(self.model.id == id).first()

    def get_all(
        self, skip: int = 0, limit: int = 100, order_by: str | None = None
    ) -> List[ModelType]:
        q = self.db.query(self.model)
        if order_by:
            col = getattr(self.model, order_by.lstrip("-"), None)
            if col:
                q = q.order_by(col.desc() if order_by.startswith("-") else col.asc())
        return q.offset(skip).limit(limit).all()

    def count(self) -> int:
        return self.db.query(func.count(self.model.id)).scalar() or 0

    def create(self, schema: CreateSchemaType) -> ModelType:
        data = schema.model_dump(exclude_unset=True)
        obj = self.model(**data)
        self.db.add(obj)
        self.db.flush()
        self.db.refresh(obj)
        return obj

    def update(self, id: uuid.UUID, schema: UpdateSchemaType) -> Optional[ModelType]:
        obj = self.get(id)
        if not obj:
            return None
        update_data = schema.model_dump(exclude_unset=True, exclude_none=True)
        for field, value in update_data.items():
            setattr(obj, field, value)
        self.db.flush()
        self.db.refresh(obj)
        return obj

    def delete(self, id: uuid.UUID) -> bool:
        obj = self.get(id)
        if not obj:
            return False
        self.db.delete(obj)
        self.db.flush()
        return True

    def search(self, q: str, fields: list[str]) -> List[ModelType]:
        clauses = []
        for field in fields:
            col = getattr(self.model, field, None)
            if col is not None:
                clauses.append(col.ilike(f"%{q}%"))
        if not clauses:
            return []
        return self.db.query(self.model).filter(or_(*clauses)).all()

    def search_paginated(
        self,
        q: str | None = None,
        filters: dict | None = None,
        page: int = 1,
        page_size: int = 50,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ) -> tuple[list[ModelType], int]:
        query = self.db.query(self.model)

        if q:
            clauses = []
            for field in self.search_fields:
                col = getattr(self.model, field, None)
                if col is not None:
                    clauses.append(col.ilike(f"%{q}%"))
            if clauses:
                query = query.filter(or_(*clauses))

        if filters:
            for key, value in filters.items():
                if value is not None:
                    col = getattr(self.model, key, None)
                    if col is not None:
                        query = query.filter(col == value)

        total = query.count()

        col = getattr(self.model, sort_by, None)
        if col is not None:
            order_fn = col.desc if sort_order == "desc" else col.asc
            query = query.order_by(order_fn())

        items = query.offset((page - 1) * page_size).limit(page_size).all()
        return items, total
