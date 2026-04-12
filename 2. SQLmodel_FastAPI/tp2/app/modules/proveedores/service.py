from fastapi import HTTPException, status
from sqlmodel import Session, select

from app.modules.proveedores.models import Proveedor
from app.modules.proveedores.schemas import ProveedorCreate, ProveedorUpdate


class ProveedorService:
    def crear(self, session: Session, payload: ProveedorCreate) -> Proveedor:
        self._validar_reglas_negocio(payload.email_contacto, payload.calificacion, payload.estado)

        if self._existe_email(session, payload.email_contacto):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Ya existe un proveedor con ese email")
        if self._existe_cuit(session, payload.cuit):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Ya existe un proveedor con ese CUIT")

        proveedor = Proveedor.model_validate(payload)
        session.add(proveedor)
        session.commit()
        session.refresh(proveedor)
        return proveedor

    def listar(
        self,
        session: Session,
        nombre: str | None = None,
        ciudad: str | None = None,
        categoria: str | None = None,
        estado: str | None = None,
        calificacion_min: int | None = None,
        calificacion_max: int | None = None,
    ) -> list[Proveedor]:
        if calificacion_min is not None and calificacion_max is not None and calificacion_min > calificacion_max:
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

        return list(session.exec(statement).all())

    def obtener(self, session: Session, proveedor_id: int) -> Proveedor:
        proveedor = session.get(Proveedor, proveedor_id)
        if not proveedor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Proveedor con id={proveedor_id} no encontrado",
            )
        return proveedor

    def actualizar(self, session: Session, proveedor_id: int, payload: ProveedorUpdate) -> Proveedor:
        proveedor = self.obtener(session, proveedor_id)
        cambios = payload.model_dump(exclude_unset=True)

        if "email_contacto" in cambios and cambios["email_contacto"] != proveedor.email_contacto:
            self._validar_reglas_negocio(
                cambios["email_contacto"],
                cambios.get("calificacion", proveedor.calificacion),
                cambios.get("estado", proveedor.estado),
            )
            if self._existe_email(session, cambios["email_contacto"]):
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Ya existe un proveedor con ese email")

        if "cuit" in cambios and cambios["cuit"] != proveedor.cuit and self._existe_cuit(session, cambios["cuit"]):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Ya existe un proveedor con ese CUIT")

        if "estado" in cambios and cambios["estado"] == "activo":
            calificacion_final = cambios.get("calificacion", proveedor.calificacion)
            if calificacion_final < 3:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Un proveedor activo debe tener calificación mínima 3",
                )

        proveedor.sqlmodel_update(cambios)
        session.add(proveedor)
        session.commit()
        session.refresh(proveedor)
        return proveedor

    def eliminar(self, session: Session, proveedor_id: int) -> None:
        proveedor = self.obtener(session, proveedor_id)
        if proveedor.estado == "activo":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="No se puede eliminar un proveedor activo. Debe inactivarse primero.",
            )
        session.delete(proveedor)
        session.commit()

    def _validar_reglas_negocio(self, email: str, calificacion: int, estado: str) -> None:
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

    def _existe_email(self, session: Session, email: str) -> bool:
        statement = select(Proveedor).where(Proveedor.email_contacto == email)
        return session.exec(statement).first() is not None

    def _existe_cuit(self, session: Session, cuit: str) -> bool:
        statement = select(Proveedor).where(Proveedor.cuit == cuit)
        return session.exec(statement).first() is not None


proveedor_service = ProveedorService()