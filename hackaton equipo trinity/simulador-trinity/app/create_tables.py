"""
Script para crear las tablas de la base de datos usando SQLAlchemy
Ejecutar: python -m app.create_tables
"""
import asyncio
from app.database import engine, Base

# Importar todos los modelos para que SQLAlchemy los registre
from app.models.db_models import UsuarioDB
from app.models.db_perfil_inversion import PerfilInversionDB
from app.models.db_simulacion import SimulacionDB, ProyeccionAnualDB
from app.models.db_alerta import AlertaDB


async def create_tables():
    """Crear todas las tablas en la base de datos"""
    print("Creando tablas en la base de datos...")
    async with engine.begin() as conn:
        # Eliminar todas las tablas (usar con cuidado en producción)
        # await conn.run_sync(Base.metadata.drop_all)
        
        # Crear todas las tablas
        await conn.run_sync(Base.metadata.create_all)
    
    print("✅ Tablas creadas exitosamente")


async def main():
    await create_tables()
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
