from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import create_db_and_tables
from app.modules.categoria.routers import router as categoria_router
from app.modules.producto.routers import router as producto_router
from app.modules.proveedores.routers import router as proveedores_router

# Importar modelos para registrar metadatos SQLModel
from app.modules.categoria import models as _categoria_models
from app.modules.producto import models as _producto_models
from app.modules.proveedores import models as _proveedor_models


@asynccontextmanager
async def lifespan(_: FastAPI):
    create_db_and_tables()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="API Integradora - Unidad 1",
        description="Arquitectura Router → Service → Schema → Model con SQLModel + PostgreSQL.",
        version="2.0.0",
        lifespan=lifespan,
    )

    app.include_router(producto_router)
    app.include_router(categoria_router)
    app.include_router(proveedores_router)

    return app


app = create_app()