from sqlmodel import SQLModel, Field


class CategoriaBase(SQLModel):
    codigo: str = Field(pattern=r"^[A-Z]{3}-\d{2}$", examples=["MUE-01"])
    descripcion: str = Field(min_length=3, examples=["Muebles de Oficina"])
    activo: bool = True


class CategoriaCreate(CategoriaBase):
    pass


class CategoriaRead(CategoriaBase):
    id: int