from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status
from sqlmodel import Session

from app.database import get_session
from app.modules.proveedores.schemas import (
    ProveedorCreate,
    ProveedorListResponse,
    ProveedorResponse,
    ProveedorUpdate,
)
from app.modules.proveedores.service import proveedor_service

router = APIRouter(prefix="/proveedores", tags=["Proveedores"])
SessionDep = Annotated[Session, Depends(get_session)]


@router.post("", response_model=ProveedorResponse, status_code=status.HTTP_201_CREATED)
def crear_proveedor(payload: ProveedorCreate, session: SessionDep) -> ProveedorResponse:
    return proveedor_service.crear(session, payload)


@router.get("", response_model=ProveedorListResponse)
def listar_proveedores(
    session: SessionDep,
    nombre: str | None = Query(default=None, min_length=2),
    ciudad: str | None = Query(default=None, min_length=2),
    categoria: str | None = Query(default=None),
    estado: str | None = Query(default=None),
    calificacion_min: int | None = Query(default=None, ge=1, le=5),
    calificacion_max: int | None = Query(default=None, ge=1, le=5),
) -> ProveedorListResponse:
    data = proveedor_service.listar(
        session,
        nombre=nombre,
        ciudad=ciudad,
        categoria=categoria,
        estado=estado,
        calificacion_min=calificacion_min,
        calificacion_max=calificacion_max,
    )
    return ProveedorListResponse(total=len(data), data=[ProveedorResponse.model_validate(p) for p in data])


@router.get("/{proveedor_id}", response_model=ProveedorResponse)
def obtener_proveedor(proveedor_id: int, session: SessionDep) -> ProveedorResponse:
    return proveedor_service.obtener(session, proveedor_id)


@router.patch("/{proveedor_id}", response_model=ProveedorResponse)
def actualizar_proveedor(proveedor_id: int, payload: ProveedorUpdate, session: SessionDep) -> ProveedorResponse:
    return proveedor_service.actualizar(session, proveedor_id, payload)


@router.delete("/{proveedor_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_proveedor(proveedor_id: int, session: SessionDep) -> Response:
    proveedor_service.eliminar(session, proveedor_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)