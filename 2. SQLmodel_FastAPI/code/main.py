from fastapi import FastAPI
from database import create_db_and_tables
from router import categoria_router, producto_router, proveedores_router
from router.hero_router import router as hero_router


app = FastAPI(
    title="Heroes API",
    description="API de ejemplo con FastAPI, SQLModel y arquitectura en capas",
    version="1.0.0",
)

# Registramos los endpoints HTTP
app.include_router(producto_router)
app.include_router(categoria_router)
app.include_router(proveedores_router)

@app.on_event("startup")
def on_startup():
    create_db_and_tables()
