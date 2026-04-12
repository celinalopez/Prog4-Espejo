from sqlmodel import Session, select

from app.modules.producto.models import Producto
from app.modules.producto.schemas import ProductoCreate


def crear(session: Session, data: ProductoCreate) -> Producto:
    nuevo = Producto.model_validate(data)
    session.add(nuevo)
    session.commit()
    session.refresh(nuevo)
    return nuevo


def obtener_todos(session: Session, skip: int, limit: int) -> list[Producto]:
    return list(session.exec(select(Producto).offset(skip).limit(limit)).all())


def obtener_por_id(session: Session, producto_id: int) -> Producto | None:
    return session.get(Producto, producto_id)


def actualizar_total(session: Session, producto_id: int, data: ProductoCreate) -> Producto | None:
    producto = session.get(Producto, producto_id)
    if not producto:
        return None

    producto.sqlmodel_update(data.model_dump())
    session.add(producto)
    session.commit()
    session.refresh(producto)
    return producto


def desactivar(session: Session, producto_id: int) -> Producto | None:
    producto = session.get(Producto, producto_id)
    if not producto:
        return None

    producto.activo = False
    session.add(producto)
    session.commit()
    session.refresh(producto)
    return producto


def obtener_estado_stock(session: Session, producto_id: int) -> dict | None:
    producto = obtener_por_id(session, producto_id)
    if not producto:
        return None

    return {
        "stock": producto.stock,
        "bajo_stock_minimo": producto.stock < producto.stock_minimo,
        "activo": producto.activo,
    }