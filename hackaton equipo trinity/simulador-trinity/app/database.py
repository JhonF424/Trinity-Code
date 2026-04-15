import os
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "mysql+aiomysql://trinity_user:trinity_pass_2026@localhost:3306/simulador_trinity")

# Crear el engine asíncrono
engine = create_async_engine(
    DATABASE_URL,
    echo=True if os.getenv("DEBUG", "False") == "True" else False,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

# Crear el sessionmaker asíncrono
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# Base para los modelos
Base = declarative_base()

# Importa los modelos ORM para registrar mappers y relaciones en SQLAlchemy.
import app.models  # noqa: E402,F401


# Dependency para obtener la sesión de base de datos
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
