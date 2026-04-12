from sqlmodel import Field, SQLModel


class Categoria(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    codigo: str = Field(index=True, unique=True, regex=r"^[A-Z]{3}-\d{2}$")
    descripcion: str = Field(min_length=3)
    activo: bool = True