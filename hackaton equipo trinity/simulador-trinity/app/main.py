from contextlib import asynccontextmanager
import logging
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import SQLAlchemyError

from app.routers import auth, simulation, register
from app.database import engine, Base


logger = logging.getLogger(__name__)

# CORS: en producción leer de ALLOWED_ORIGINS; en desarrollo permitir todo
_raw_origins = os.getenv("ALLOWED_ORIGINS", "*")
ALLOWED_ORIGINS = (
    [o.strip() for o in _raw_origins.split(",")]
    if _raw_origins != "*"
    else ["*"]
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Crear las tablas si no existen
    try:
        async with engine.begin() as conn:
            # En producción, usa Alembic para migraciones
            # await conn.run_sync(Base.metadata.create_all)
            pass
    except (OSError, SQLAlchemyError) as error:
        logger.warning("No fue posible conectar a la base de datos al iniciar la aplicacion: %s", error)
    yield
    # Shutdown
    await engine.dispose()


app = FastAPI(
    title="Simulador de riesgo Trinity",
    description="Simulador de perfiles de riesgo en portafolios de inversión de pensión voluntaria",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Acá debemos definir los routers 
#app.include_router(portfolio.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1")
app.include_router(simulation.router, prefix="/api/v1")
app.include_router(register.router, prefix="/api/v1/register", tags=["Registro"])


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/health/db")
async def health_db():
    """Verificar la conexión a la base de datos"""
    from sqlalchemy import text
    from app.database import get_db
    try:
        async for db in get_db():
            # Intentar ejecutar una consulta simple
            result = await db.execute(text("SELECT 1"))
            return {"status": "ok", "database": "connected"}
    except Exception as e:
        return {"status": "error", "database": "disconnected", "error": str(e)}