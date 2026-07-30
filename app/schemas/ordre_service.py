import uuid
from datetime import datetime

from pydantic import BaseModel, field_validator

VALID_OS_TYPES = ["Commencement", "Reprise", "Arr\u00eat"]


class OrdreServiceCreate(BaseModel):
    type_os: str
    num_os: str
    num_marche: str | None = None
    marche_id: uuid.UUID | None = None
    objet_marche: str | None = None
    directeur: str = ""
    societe: str | None = None
    gerant: str | None = None
    date_effet: str | None = None
    num_registre: str | None = None
    date_signature: str | None = None
    motif: str | None = None
    chemin_word: str | None = None
    chemin_pdf: str | None = None

    @field_validator("type_os")
    @classmethod
    def valid_type(cls, v: str) -> str:
        if v not in VALID_OS_TYPES:
            raise ValueError(
                f"Type d'OS invalide. Valeurs accept\u00e9es: {', '.join(VALID_OS_TYPES)}"
            )
        return v

    @field_validator("num_os")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Le num\u00e9ro d'OS ne peut pas \u00eatre vide")
        return v.strip()


class OrdreServiceUpdate(BaseModel):
    type_os: str | None = None
    num_os: str | None = None
    num_marche: str | None = None
    marche_id: uuid.UUID | None = None
    objet_marche: str | None = None
    directeur: str | None = None
    societe: str | None = None
    gerant: str | None = None
    date_effet: str | None = None
    num_registre: str | None = None
    date_signature: str | None = None
    motif: str | None = None
    chemin_word: str | None = None
    chemin_pdf: str | None = None

    @field_validator("type_os")
    @classmethod
    def valid_type(cls, v: str | None) -> str | None:
        if v is not None and v not in VALID_OS_TYPES:
            raise ValueError(
                f"Type d'OS invalide. Valeurs accept\u00e9es: {', '.join(VALID_OS_TYPES)}"
            )
        return v

    @field_validator("num_os")
    @classmethod
    def not_empty_if_provided(cls, v: str | None) -> str | None:
        if v is not None and not v.strip():
            raise ValueError("Le num\u00e9ro d'OS ne peut pas \u00eatre vide")
        return v.strip() if v else v


class OrdreServiceResponse(BaseModel):
    id: uuid.UUID
    type_os: str
    num_os: str
    num_marche: str | None
    marche_id: uuid.UUID | None
    objet_marche: str | None
    directeur: str
    societe: str | None
    gerant: str | None
    date_effet: str | None
    num_registre: str | None
    date_signature: str | None
    motif: str | None
    chemin_word: str | None
    chemin_pdf: str | None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class SettingCreate(BaseModel):
    key: str
    value: str = ""
    description: str = ""


class SettingUpdate(BaseModel):
    id: uuid.UUID
    value: str | None = None
    description: str | None = None


class SettingResponse(BaseModel):
    id: uuid.UUID
    key: str
    value: str
    description: str
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class ActivityLogResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID | None
    username: str
    action: str
    resource_type: str
    resource_id: str
    details: str
    ip_address: str
    created_at: datetime | None = None

    model_config = {"from_attributes": True}
