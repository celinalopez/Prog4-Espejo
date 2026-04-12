from fastapi import APIRouter, Query, Response, status

from app.modules.proveedores.schemas import (
    ProveedorCreate,
    ProveedorListResponse,
    ProveedorResponse,
    ProveedorUpdate,
)
from app.modules.proveedores.service import proveedor_service

router = APIRouter(prefix="/proveedores", tags=["Proveedores"])


@router.post("", response_model=ProveedorResponse, status_code=status.HTTP_201_CREATED)
def crear_proveedor(payload: ProveedorCreate) -> ProveedorResponse:
    return proveedor_service.crear(payload)


@router.get("", response_model=ProveedorListResponse)
def listar_proveedores(
    nombre: str | None = Query(default=None, min_length=2),
    ciudad: str | None = Query(default=None, min_length=2),
    categoria: str | None = Query(default=None),
    estado: str | None = Query(default=None),
    calificacion_min: int | None = Query(default=None, ge=1, le=5),
    calificacion_max: int | None = Query(default=None, ge=1, le=5),
) -> ProveedorListResponse:
    data = proveedor_service.listar(
        nombre=nombre,
        ciudad=ciudad,
        categoria=categoria,
        estado=estado,
        calificacion_min=calificacion_min,
        calificacion_max=calificacion_max,
    )
    return ProveedorListResponse(total=len(data), data=data)


@router.get("/{proveedor_id}", response_model=ProveedorResponse)
def obtener_proveedor(proveedor_id: int) -> ProveedorResponse:
    return proveedor_service.obtener(proveedor_id)


@router.patch("/{proveedor_id}", response_model=ProveedorResponse)
def actualizar_proveedor(
    proveedor_id: int, payload: ProveedorUpdate
) -> ProveedorResponse:
    return proveedor_service.actualizar(proveedor_id, payload)


@router.delete("/{proveedor_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_proveedor(proveedor_id: int) -> Response:
    proveedor_service.eliminar(proveedor_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
