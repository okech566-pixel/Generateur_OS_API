import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Uuid

from app.database.base import Base, UUIDMixin


class OrdreService(UUIDMixin, Base):
    __tablename__ = "ordres_service"

    type_os: Mapped[str] = mapped_column(String(50), nullable=False)
    num_os: Mapped[str] = mapped_column(String(50), nullable=False)
    num_marche: Mapped[str] = mapped_column(String(100), nullable=True)
    marche_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, ForeignKey("marches.id", ondelete="SET NULL"), nullable=True
    )
    objet_marche: Mapped[str] = mapped_column(String(500), default="")
    directeur: Mapped[str] = mapped_column(String(255), default="")
    societe: Mapped[str] = mapped_column(String(255), default="")
    gerant: Mapped[str] = mapped_column(String(255), default="")
    date_effet: Mapped[str] = mapped_column(String(50), default="")
    num_registre: Mapped[str] = mapped_column(String(100), default="")
    date_signature: Mapped[str] = mapped_column(String(50), default="")
    motif: Mapped[str] = mapped_column(String(500), default="")
    chemin_word: Mapped[str] = mapped_column(String(500), default="")
    chemin_pdf: Mapped[str] = mapped_column(String(500), default="")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    marche: Mapped["Marche | None"] = relationship("Marche", back_populates="ordres_service")

    __table_args__ = (
        UniqueConstraint("num_marche", "num_os", name="uq_marche_os"),
    )
