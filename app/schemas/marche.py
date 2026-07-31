import uuid
from datetime import datetime

from pydantic import BaseModel, field_validator


class MarcheCreate(BaseModel):
    numero_marche: str
    objet_marche: str = ""
    societe: str = ""
    gerant: str = ""
    directeur: str = ""
    date_creation: str = ""

    @field_validator("numero_marche")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Le num\u00e9ro de march\u00e9 ne peut pas \u00eatre vide")
        return v.strip()


class MarcheUpdate(BaseModel):
    numero_marche: str | None = None
    objet_marche: str | None = None
    societe: str | None = None
    gerant: str | None = None
    directeur: str | None = None
    date_creation: str | None = None

    @field_validator("numero_marche")
    @classmethod
    def not_empty_if_provided(cls, v: str | None) -> str | None:
        if v is not None and not v.strip():
            raise ValueError("Le num\u00e9ro de march\u00e9 ne peut pas \u00eatre vide")
        return v.strip() if v else v


class MarcheResponse(BaseModel):
    id: uuid.UUID
    numero_marche: str
    objet_marche: str
    societe: str
    gerant: str
    directeur: str
    date_creation: str
    created_at: datetime | None = None
    updated_at: datetime | None = None
    ordres_service: list["OrdreServiceResponse"] | None = None

    model_config = {"from_attributes": True}


from app.schemas.ordre_service import OrdreServiceResponse
MarcheResponse.model_rebuild()
