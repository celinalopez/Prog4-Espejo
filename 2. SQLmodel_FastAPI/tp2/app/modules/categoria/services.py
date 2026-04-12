from fastapi import HTTPException, status
from sqlmodel import Session, select

from app.modules.categoria.models import Categoria
from app.modules.categoria.schemas import CategoriaCreate


def crear(session: Session, data: CategoriaCreate) -> Categoria:
    existente = session.exec(select(Categoria).where(Categoria.codigo == data.codigo)).first()
    if existente:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="El código ya existe")

    nueva = Categoria.model_validate(data)
    session.add(nueva)
    session.commit()
    session.refresh(nueva)
    return nueva


def obtener_todas(session: Session, skip: int = 0, limit: int = 10) -> list[Categoria]:
    return list(session.exec(select(Categoria).offset(skip).limit(limit)).all())


def obtener_por_id(session: Session, categoria_id: int) -> Categoria | None:
    return session.get(Categoria, categoria_id)


def actualizar_total(session: Session, categoria_id: int, data: CategoriaCreate) -> Categoria | None:
    categoria = session.get(Categoria, categoria_id)
    if not categoria:
        return None

    existente = session.exec(
        select(Categoria).where(Categoria.codigo == data.codigo, Categoria.id != categoria_id)
    ).first()
    if existente:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="El código ya existe")

    categoria.sqlmodel_update(data.model_dump())
    session.add(categoria)
    session.commit()
    session.refresh(categoria)
    return categoria


def desactivar(session: Session, categoria_id: int) -> Categoria | None:
    categoria = session.get(Categoria, categoria_id)
    if not categoria:
        return None

    categoria.activo = False
    session.add(categoria)
    session.commit()
    session.refresh(categoria)
    return categoria