from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlmodel import Session

from app.database import get_session
from . import schemas, services

router = APIRouter(prefix="/productos", tags=["Productos"])
SessionDep = Annotated[Session, Depends(get_session)]


@router.post("/", response_model=schemas.ProductoRead, status_code=status.HTTP_201_CREATED)
def alta_producto(producto: schemas.ProductoCreate, session: SessionDep):
    return services.crear(session, producto)


@router.get("/", response_model=list[schemas.ProductoRead], status_code=status.HTTP_200_OK)
def listar_productos(session: SessionDep, skip: int = Query(0, ge=0), limit: int = Query(10, le=50)):
    return services.obtener_todos(session, skip, limit)


@router.get("/{id}", response_model=schemas.ProductoRead, status_code=status.HTTP_200_OK)
def detalle_producto(session: SessionDep, id: int = Path(..., gt=0)):
    producto = services.obtener_por_id(session, id)
    if not producto:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
    return producto


@router.put("/{id}", response_model=schemas.ProductoRead, status_code=status.HTTP_200_OK)
def actualizar_producto(producto: schemas.ProductoCreate, session: SessionDep, id: int = Path(..., gt=0)):
    actualizado = services.actualizar_total(session, id, producto)
    if not actualizado:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
    return actualizado


@router.put("/{id}/desactivar", response_model=schemas.ProductoRead, status_code=status.HTTP_200_OK)
def borrado_logico(session: SessionDep, id: int = Path(..., gt=0)):
    desactivado = services.desactivar(session, id)
    if not desactivado:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
    return desactivado


@router.get("/{id}/stock", response_model=schemas.ProductoStockResponse, status_code=status.HTTP_200_OK)
def consultar_stock(session: SessionDep, id: int = Path(..., gt=0)):
    resultado = services.obtener_estado_stock(session, id)
    if not resultado:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
    return resultado