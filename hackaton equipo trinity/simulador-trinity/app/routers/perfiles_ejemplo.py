"""
Ejemplo de router con conexión a base de datos MySQL
Puedes usar este código como referencia en tus routers
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.db_perfil_inversion import PerfilInversionDB
from pydantic import BaseModel

router = APIRouter(
    prefix="/perfiles",
    tags=["Perfiles de Inversión"]
)


# Schemas de respuesta
class PerfilResponse(BaseModel):
    id: int
    nombre: str
    descripcion: str | None
    rentabilidad_esperada: float | None
    volatilidad: float | None
    porcentaje_renta_variable: float | None
    porcentaje_renta_fija: float | None

    class Config:
        from_attributes = True


@router.get("/", response_model=List[PerfilResponse])
async def listar_perfiles(db: AsyncSession = Depends(get_db)):
    """
    Listar todos los perfiles de inversión disponibles.
    
    Ejemplo de cómo hacer una consulta SELECT con SQLAlchemy async.
    """
    result = await db.execute(select(PerfilInversionDB))
    perfiles = result.scalars().all()
    return perfiles


@router.get("/{perfil_id}", response_model=PerfilResponse)
async def obtener_perfil(perfil_id: int, db: AsyncSession = Depends(get_db)):
    """
    Obtener un perfil de inversión específico por ID.
    
    Ejemplo de cómo hacer una consulta SELECT con filtro.
    """
    result = await db.execute(
        select(PerfilInversionDB).where(PerfilInversionDB.id == perfil_id)
    )
    perfil = result.scalar_one_or_none()
    
    if not perfil:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Perfil con ID {perfil_id} no encontrado"
        )
    
    return perfil


@router.get("/nombre/{nombre}", response_model=PerfilResponse)
async def obtener_perfil_por_nombre(nombre: str, db: AsyncSession = Depends(get_db)):
    """
    Obtener un perfil de inversión por nombre.
    
    Ejemplo útil para buscar perfiles como 'Conservador', 'Moderado', 'Agresivo'.
    """
    result = await db.execute(
        select(PerfilInversionDB).where(PerfilInversionDB.nombre == nombre)
    )
    perfil = result.scalar_one_or_none()
    
    if not perfil:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Perfil '{nombre}' no encontrado"
        )
    
    return perfil
