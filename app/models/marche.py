import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, UUIDMixin


class Marche(UUIDMixin, Base):
    __tablename__ = "marches"

    numero_marche: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    objet_marche: Mapped[str] = mapped_column(String(500), nullable=False, default="")
    societe: Mapped[str] = mapped_column(String(255), default="")
    gerant: Mapped[str] = mapped_column(String(255), default="")
    directeur: Mapped[str] = mapped_column(String(255), default="")
    date_creation: Mapped[str] = mapped_column(String(50), default="")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    ordres_service: Mapped[list["OrdreService"]] = relationship(
        "OrdreService", back_populates="marche", cascade="all, delete-orphan"
    )
