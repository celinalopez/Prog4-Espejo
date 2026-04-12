from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class ProveedorBase(BaseModel):
    nombre: str = Field(min_length=3, max_length=120)
    email_contacto: EmailStr
    telefono: str = Field(min_length=8, max_length=20)
    ciudad: str = Field(min_length=2, max_length=80)
    categoria: Literal["insumos", "logistica", "tecnologia", "servicios"]
    calificacion: int = Field(ge=1, le=5)
    estado: Literal["activo", "inactivo"] = "activo"
    cuit: str = Field(min_length=11, max_length=13)

    @field_validator("telefono")
    @classmethod
    def validar_telefono(cls, value: str) -> str:
        normalizado = value.replace("-", "").replace(" ", "")
        if not normalizado.isdigit():
            raise ValueError(
                "El teléfono solo puede contener números, guiones o espacios"
            )
        return value

    @field_validator("cuit")
    @classmethod
    def validar_cuit(cls, value: str) -> str:
        digitos = value.replace("-", "")
        if not digitos.isdigit() or len(digitos) != 11:
            raise ValueError("CUIT inválido. Debe contener 11 dígitos")
        return value


class ProveedorCreate(ProveedorBase):
    pass


class ProveedorUpdate(BaseModel):
    nombre: str | None = Field(default=None, min_length=3, max_length=120)
    email_contacto: EmailStr | None = None
    telefono: str | None = Field(default=None, min_length=8, max_length=20)
    ciudad: str | None = Field(default=None, min_length=2, max_length=80)
    categoria: Literal["insumos", "logistica", "tecnologia", "servicios"] | None = None
    calificacion: int | None = Field(default=None, ge=1, le=5)
    estado: Literal["activo", "inactivo"] | None = None
    cuit: str | None = Field(default=None, min_length=11, max_length=13)

    @field_validator("telefono")
    @classmethod
    def validar_telefono(cls, value: str | None) -> str | None:
        if value is None:
            return value
        normalizado = value.replace("-", "").replace(" ", "")
        if not normalizado.isdigit():
            raise ValueError(
                "El teléfono solo puede contener números, guiones o espacios"
            )
        return value

    @field_validator("cuit")
    @classmethod
    def validar_cuit(cls, value: str | None) -> str | None:
        if value is None:
            return value
        digitos = value.replace("-", "")
        if not digitos.isdigit() or len(digitos) != 11:
            raise ValueError("CUIT inválido. Debe contener 11 dígitos")
        return value


class ProveedorResponse(ProveedorBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    fecha_alta: datetime


class ProveedorListResponse(BaseModel):
    total: int
    data: list[ProveedorResponse]