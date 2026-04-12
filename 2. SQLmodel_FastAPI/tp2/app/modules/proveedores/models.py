from datetime import datetime, timezone
from typing import Literal

from pydantic import EmailStr
from sqlmodel import Field, SQLModel


class Proveedor(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nombre: str = Field(min_length=3, max_length=120)
    email_contacto: EmailStr = Field(index=True, unique=True)
    telefono: str = Field(min_length=8, max_length=20)
    ciudad: str = Field(min_length=2, max_length=80)
    categoria: Literal["insumos", "logistica", "tecnologia", "servicios"]
    calificacion: int = Field(ge=1, le=5)
    estado: Literal["activo", "inactivo"] = "activo"
    cuit: str = Field(index=True, unique=True, min_length=11, max_length=13)
    fecha_alta: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))