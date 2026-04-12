from sqlmodel import SQLModel, Field


class ProductoBase(SQLModel):
    nombre: str = Field(examples=["Silla de Oficina"])
    categoria: str = Field(pattern=r"^[A-Z]{3}-\d{2}$", examples=["MUE-01"])
    precio: float = Field(gt=0, examples=[150.50])
    stock: int = Field(ge=0, examples=[20])
    stock_minimo: int = Field(ge=0, examples=[5])
    activo: bool = True


class ProductoCreate(ProductoBase):
    pass


class ProductoRead(ProductoBase):
    id: int


class ProductoStockResponse(SQLModel):
    stock: int
    bajo_stock_minimo: bool
    activo: bool