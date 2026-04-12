from datetime import datetime
from typing import Optional

from sqlmodel import SQLModel, Field


class Proveedor(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str
    email_contacto: str = Field(index=True, unique=True)
    telefono: str
    ciudad: str = Field(index=True)
    categoria: str = Field(index=True)
    calificacion: int
    estado: str = "activo"
    cuit: str = Field(index=True, unique=True)
    fecha_alta: datetime = Field(default_factory=datetime.utcnow)