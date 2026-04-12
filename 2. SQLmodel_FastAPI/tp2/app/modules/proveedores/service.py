from datetime import datetime

from fastapi import HTTPException, status
from sqlmodel import Session, select

from app.modules.proveedores.models import Proveedor
from app.modules.proveedores.schemas import (
    ProveedorCreate,
    ProveedorResponse,
    ProveedorUpdate,
)


class ProveedorService:
    # CREATE
    def crear(self, session: Session, payload: ProveedorCreate) -> ProveedorResponse:
        self._validar_reglas_negocio(
            payload.email_contacto,
            payload.calificacion,
            payload.estado,
        )

        if self._existe_email(session, payload.email_contacto):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Ya existe un proveedor con ese email",
            )

        if self._existe_cuit(session, payload.cuit):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Ya existe un proveedor con ese CUIT",
            )

        proveedor = Proveedor(
            nombre=payload.nombre,
            email_contacto=payload.email_contacto,
            telefono=payload.telefono,
            ciudad=payload.ciudad,
            categoria=payload.categoria,
            calificacion=payload.calificacion,
            estado=payload.estado,
            cuit=payload.cuit,
            fecha_alta=datetime.utcnow(),
        )

        session.add(proveedor)
        session.commit()
        session.refresh(proveedor)
        return proveedor

    # LISTAR
    def listar(
        self,
        session: Session,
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

        statement = select(Proveedor)

        if nombre:
            statement = statement.where(Proveedor.nombre.ilike(f"%{nombre}%"))
        if ciudad:
            statement = statement.where(Proveedor.ciudad.ilike(ciudad))
        if categoria:
            statement = statement.where(Proveedor.categoria == categoria)
        if estado:
            statement = statement.where(Proveedor.estado == estado)
        if calificacion_min is not None:
            statement = statement.where(Proveedor.calificacion >= calificacion_min)
        if calificacion_max is not None:
            statement = statement.where(Proveedor.calificacion <= calificacion_max)

        return session.exec(statement).all()

    # GET
    def obtener(self, session: Session, proveedor_id: int) -> ProveedorResponse:
        proveedor = session.get(Proveedor, proveedor_id)
        if not proveedor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Proveedor con id={proveedor_id} no encontrado",
            )
        return proveedor

    # UPDATE
    def actualizar(
        self,
        session: Session,
        proveedor_id: int,
        payload: ProveedorUpdate,
    ) -> ProveedorResponse:
        proveedor = self.obtener(session, proveedor_id)
        cambios = payload.model_dump(exclude_unset=True)

        if "email_contacto" in cambios and cambios["email_contacto"] != proveedor.email_contacto:
            self._validar_reglas_negocio(
                cambios["email_contacto"],
                cambios.get("calificacion", proveedor.calificacion),
                cambios.get("estado", proveedor.estado),
            )
            if self._existe_email(session, cambios["email_contacto"], proveedor_id):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Ya existe un proveedor con ese email",
                )

        if "cuit" in cambios and cambios["cuit"] != proveedor.cuit:
            if self._existe_cuit(session, cambios["cuit"], proveedor_id):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Ya existe un proveedor con ese CUIT",
                )

        estado_final = cambios.get("estado", proveedor.estado)
        calificacion_final = cambios.get("calificacion", proveedor.calificacion)
        email_final = cambios.get("email_contacto", proveedor.email_contacto)

        self._validar_reglas_negocio(
            email_final,
            calificacion_final,
            estado_final,
        )

        for field, value in cambios.items():
            setattr(proveedor, field, value)

        session.add(proveedor)
        session.commit()
        session.refresh(proveedor)
        return proveedor

    # DELETE
    def eliminar(self, session: Session, proveedor_id: int) -> None:
        proveedor = self.obtener(session, proveedor_id)

        if proveedor.estado == "activo":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="No se puede eliminar un proveedor activo. Debe inactivarse primero.",
            )

        session.delete(proveedor)
        session.commit()

    # VALIDACIONES
    def _validar_reglas_negocio(
        self,
        email: str,
        calificacion: int,
        estado: str,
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

    def _existe_email(
        self,
        session: Session,
        email: str,
        exclude_id: int | None = None,
    ) -> bool:
        statement = select(Proveedor).where(Proveedor.email_contacto == email)

        if exclude_id is not None:
            statement = statement.where(Proveedor.id != exclude_id)

        proveedor = session.exec(statement).first()
        return proveedor is not None

    def _existe_cuit(
        self,
        session: Session,
        cuit: str,
        exclude_id: int | None = None,
    ) -> bool:
        statement = select(Proveedor)

        proveedores = session.exec(statement).all()
        cuit_digits = cuit.replace("-", "")

        for proveedor in proveedores:
            if exclude_id is not None and proveedor.id == exclude_id:
                continue
            if proveedor.cuit.replace("-", "") == cuit_digits:
                return True

        return False


proveedor_service = ProveedorService()