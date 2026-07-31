from typing import Optional

from sqlalchemy.orm import Session

from app.models.marche import Marche
from app.repositories.base import BaseRepository
from app.schemas.marche import MarcheCreate, MarcheUpdate


class MarcheRepository(BaseRepository[Marche, MarcheCreate, MarcheUpdate]):
    search_fields = ["numero_marche", "objet_marche", "societe", "gerant", "directeur"]

    def __init__(self, db: Session):
        super().__init__(Marche, db)

    def get_by_numero(self, numero: str) -> Optional[Marche]:
        return self.db.query(Marche).filter(
            Marche.numero_marche == numero
        ).first()
