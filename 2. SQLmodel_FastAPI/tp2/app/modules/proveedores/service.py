from datetime import datetime

from fastapi import HTTPException, status

from app.modules.proveedores.schemas import (
    ProveedorCreate,
    ProveedorResponse,
    ProveedorUpdate,
)


class ProveedorService:
    def __init__(self) -> None:
        self._proveedores: list[ProveedorResponse] = []
        self._next_id = 1

    # CREATE
    def crear(self, payload: ProveedorCreate) -> ProveedorResponse:
        self._validar_reglas_negocio(
            payload.email_contacto, payload.calificacion, payload.estado
        )

        if self._existe_email(payload.email_contacto):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Ya existe un proveedor con ese email",
            )
        if self._existe_cuit(payload.cuit):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Ya existe un proveedor con ese CUIT",
            )

        proveedor = ProveedorResponse(
            id=self._next_id,
            fecha_alta=datetime.utcnow(),
            **payload.model_dump(),
        )
        self._proveedores.append(proveedor)
        self._next_id += 1
        return proveedor

    # LISTAR
    def listar(
        self,
        nombre: str | None = None,
        ciudad: str | None = None,
        categoria: str | None = None,
        estado: str | None = None,
        calificacion_min: int | None = None,
        calificacion_max: int | None = None,
    ) -> list[ProveedorResponse]:
        if (
            calificacion_min is not None
            and calificacion_max is not None
            and calificacion_min > calificacion_max
        ):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="calificacion_min no puede ser mayor a calificacion_max",
            )

        resultado = self._proveedores

        if nombre:
            nombre_lower = nombre.lower()
            resultado = [p for p in resultado if nombre_lower in p.nombre.lower()]
        if ciudad:
            ciudad_lower = ciudad.lower()
            resultado = [p for p in resultado if p.ciudad.lower() == ciudad_lower]
        if categoria:
            resultado = [p for p in resultado if p.categoria == categoria]
        if estado:
            resultado = [p for p in resultado if p.estado == estado]
        if calificacion_min is not None:
            resultado = [p for p in resultado if p.calificacion >= calificacion_min]
        if calificacion_max is not None:
            resultado = [p for p in resultado if p.calificacion <= calificacion_max]

        return resultado

    # GET
    def obtener(self, proveedor_id: int) -> ProveedorResponse:
        proveedor = self._buscar_por_id(proveedor_id)
        if not proveedor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Proveedor con id={proveedor_id} no encontrado",
            )
        return proveedor

    # UPDATE
    def actualizar(
        self, proveedor_id: int, payload: ProveedorUpdate
    ) -> ProveedorResponse:
        proveedor = self.obtener(proveedor_id)

        cambios = payload.model_dump(exclude_unset=True)
        if (
            "email_contacto" in cambios
            and cambios["email_contacto"] != proveedor.email_contacto
        ):
            self._validar_reglas_negocio(
                cambios["email_contacto"],
                cambios.get("calificacion", proveedor.calificacion),
                cambios.get("estado", proveedor.estado),
            )
            if self._existe_email(cambios["email_contacto"]):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Ya existe un proveedor con ese email",
                )

        if "estado" in cambios and cambios["estado"] == "activo":
            calificacion_final = cambios.get("calificacion", proveedor.calificacion)
            if calificacion_final < 3:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Un proveedor activo debe tener calificación mínima 3",
                )

        actualizado = proveedor.model_copy(update=cambios)
        idx = self._proveedores.index(proveedor)
        self._proveedores[idx] = actualizado
        return actualizado

    # DELETE
    def eliminar(self, proveedor_id: int) -> None:
        proveedor = self.obtener(proveedor_id)
        if proveedor.estado == "activo":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="No se puede eliminar un proveedor activo. Debe inactivarse primero.",
            )
        self._proveedores.remove(proveedor)

    # VALIDACIONES
    def _validar_reglas_negocio(
        self, email: str, calificacion: int, estado: str
    ) -> None:
        dominio_bloqueado = {"mailinator.com", "tempmail.com"}
        dominio_email = email.split("@")[-1].lower()
        if dominio_email in dominio_bloqueado:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="El dominio de email no está permitido para proveedores",
            )

        if estado == "activo" and calificacion < 3:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Un proveedor activo debe tener calificación mínima 3",
            )

    def _buscar_por_id(self, proveedor_id: int) -> ProveedorResponse | None:
        return next((p for p in self._proveedores if p.id == proveedor_id), None)

    def _existe_email(self, email: str) -> bool:
        return any(p.email_contacto.lower() == email.lower() for p in self._proveedores)

    def _existe_cuit(self, cuit: str) -> bool:
        cuit_digits = cuit.replace("-", "")
        return any(p.cuit.replace("-", "") == cuit_digits for p in self._proveedores)


proveedor_service = ProveedorService()
