from typing import Optional
from sqlmodel import SQLModel, Field

class Hero(SQLModel, table=True):
    # ID generado por la base de datos
    id: Optional[int] = Field(default=None, primary_key=True)

    # Datos de negocio
    name: str
    secret_name: str
    age: Optional[int] = None