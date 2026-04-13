"""
EJEMPLO COMPLETO: Cómo integrar la simulación con la base de datos

Este archivo muestra cómo modificar el router de simulation.py
para guardar las simulaciones en la base de datos.
"""

from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, Field

from app.database import get_db
from app.models.usuario import Usuario
from app.models.perfil_inversion import PerfilInversion
from app.models.simulacion import SimulacionResponse, ProyeccionAnual
from app.models.db_models import UsuarioDB
from app.models.db_perfil_inversion import PerfilInversionDB
from app.models.db_simulacion import SimulacionDB, ProyeccionAnualDB
from app.engine.simulation import SimulationEngine

router = APIRouter(prefix="/simulation", tags=["Simulación"])


# ============================================
# REQUEST MODELS
# ============================================

class SimulacionRequest(BaseModel):
    """Datos de entrada para la simulación"""
    usuario: Usuario
    perfil: str = Field(..., description="Nombre del perfil: Conservador, Moderado, Agresivo")


# ============================================
# ENDPOINT PARA EJECUTAR SIMULACIÓN
# ============================================

@router.post("/run", response_model=SimulacionResponse)
async def ejecutar_simulacion(
    request: SimulacionRequest,
    guardar: bool = True,  # Parámetro para controlar si se guarda en BD
    usuario_id: int | None = None,  # ID del usuario autenticado (si aplica)
    db: AsyncSession = Depends(get_db)
):
    """
    Ejecutar una simulación de inversión y opcionalmente guardarla en la base de datos.
    
    Parámetros:
    - request: Datos del usuario y perfil seleccionado
    - guardar: Si es True, guarda la simulación en la BD
    - usuario_id: ID del usuario autenticado (obtenerlo del token JWT)
    - db: Sesión de base de datos (inyectada automáticamente)
    """
    
    # 1. Obtener el perfil de inversión desde la BD
    result = await db.execute(
        select(PerfilInversionDB).where(PerfilInversionDB.nombre == request.perfil)
    )
    perfil_db = result.scalar_one_or_none()
    
    if not perfil_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Perfil '{request.perfil}' no encontrado"
        )
    
    # 2. Crear el objeto PerfilInversion para el simulador
    perfil = PerfilInversion(
        nombre=perfil_db.nombre,
        descripcion=perfil_db.descripcion or "",
        rentabilidad_esperada=float(perfil_db.rentabilidad_esperada),
        volatilidad=float(perfil_db.volatilidad),
        porcentaje_renta_variable=float(perfil_db.porcentaje_renta_variable),
        porcentaje_renta_fija=float(perfil_db.porcentaje_renta_fija),
    )
    
    # 3. Ejecutar la simulación (tu lógica existente)
    engine = SimulationEngine()
    resultado = engine.simular(
        usuario=request.usuario,
        perfil=perfil
    )
    
    # 4. Guardar en la base de datos (si se solicitó)
    if guardar and usuario_id:
        try:
            # Crear registro de simulación
            simulacion = SimulacionDB(
                usuario_id=usuario_id,
                perfil_id=perfil_db.id,
                edad=request.usuario.edad,
                horizonte=request.usuario.horizonte,
                tipo_aporte=request.usuario.tipo_aporte,
                monto_aporte=float(request.usuario.monto_aporte),
                incremento_anual_aporte=float(resultado.incremento_anual_aporte_pct),
                capital_proyectado=float(resultado.capital_proyectado),
                total_aportado=float(resultado.total_aportado),
                rendimiento_estimado=float(resultado.rendimiento_estimado),
                version_modelo="v1.0.0",
            )
            db.add(simulacion)
            await db.flush()  # Para obtener el ID de la simulación
            
            # Crear registros de proyecciones anuales
            for proyeccion in resultado.proyeccion_anual:
                proyeccion_db = ProyeccionAnualDB(
                    simulacion_id=simulacion.id,
                    anio=proyeccion.anio,
                    edad=proyeccion.edad,
                    aporte_anual=float(proyeccion.aporte_anual),
                    saldo_estimado=float(proyeccion.saldo_estimado),
                )
                db.add(proyeccion_db)
            
            await db.commit()
            
        except Exception as e:
            await db.rollback()
            # No fallar si el guardado falla, solo loggear
            print(f"Error al guardar simulación: {str(e)}")
    
    return resultado


# ============================================
# ENDPOINT PARA HISTORIAL DE SIMULACIONES
# ============================================

@router.get("/history", response_model=List[dict])
async def obtener_historial(
    usuario_id: int,  # Obtener del token JWT
    skip: int = 0,
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    """
    Obtener el historial de simulaciones de un usuario.
    
    Parámetros:
    - usuario_id: ID del usuario autenticado
    - skip: Número de registros a saltar (paginación)
    - limit: Número máximo de registros a devolver
    """
    
    # Consultar simulaciones del usuario
    result = await db.execute(
        select(SimulacionDB, PerfilInversionDB)
        .join(PerfilInversionDB, SimulacionDB.perfil_id == PerfilInversionDB.id)
        .where(SimulacionDB.usuario_id == usuario_id)
        .order_by(SimulacionDB.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    
    simulaciones = []
    for sim, perfil in result.all():
        simulaciones.append({
            "id": sim.id,
            "perfil": perfil.nombre,
            "edad": sim.edad,
            "horizonte": sim.horizonte,
            "tipo_aporte": sim.tipo_aporte,
            "monto_aporte": float(sim.monto_aporte),
            "capital_proyectado": float(sim.capital_proyectado) if sim.capital_proyectado else None,
            "total_aportado": float(sim.total_aportado) if sim.total_aportado else None,
            "rendimiento_estimado": float(sim.rendimiento_estimado) if sim.rendimiento_estimado else None,
            "fecha": sim.created_at.isoformat(),
        })
    
    return simulaciones


# ============================================
# ENDPOINT PARA DETALLE DE SIMULACIÓN
# ============================================

@router.get("/history/{simulacion_id}", response_model=dict)
async def obtener_simulacion(
    simulacion_id: int,
    usuario_id: int,  # Obtener del token JWT para validar permisos
    db: AsyncSession = Depends(get_db)
):
    """
    Obtener el detalle completo de una simulación específica.
    
    Incluye todas las proyecciones anuales.
    """
    
    # Consultar la simulación
    result = await db.execute(
        select(SimulacionDB, PerfilInversionDB)
        .join(PerfilInversionDB, SimulacionDB.perfil_id == PerfilInversionDB.id)
        .where(SimulacionDB.id == simulacion_id)
        .where(SimulacionDB.usuario_id == usuario_id)  # Validar que pertenece al usuario
    )
    
    row = result.first()
    if not row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Simulación no encontrada"
        )
    
    simulacion, perfil = row
    
    # Consultar proyecciones anuales
    result = await db.execute(
        select(ProyeccionAnualDB)
        .where(ProyeccionAnualDB.simulacion_id == simulacion_id)
        .order_by(ProyeccionAnualDB.anio)
    )
    proyecciones = result.scalars().all()
    
    return {
        "id": simulacion.id,
        "perfil": perfil.nombre,
        "descripcion_perfil": perfil.descripcion,
        "edad_actual": simulacion.edad,
        "edad_retiro": simulacion.edad + simulacion.horizonte,
        "horizonte_anios": simulacion.horizonte,
        "tipo_aporte": simulacion.tipo_aporte,
        "monto_aporte": float(simulacion.monto_aporte),
        "incremento_anual_aporte_pct": float(simulacion.incremento_anual_aporte),
        "rentabilidad_estimada_anual_pct": float(perfil.rentabilidad_esperada),
        "riesgo_estimado_anual_pct": float(perfil.volatilidad),
        "capital_proyectado": float(simulacion.capital_proyectado) if simulacion.capital_proyectado else None,
        "total_aportado": float(simulacion.total_aportado) if simulacion.total_aportado else None,
        "rendimiento_estimado": float(simulacion.rendimiento_estimado) if simulacion.rendimiento_estimado else None,
        "fecha": simulacion.created_at.isoformat(),
        "proyeccion_anual": [
            {
                "anio": p.anio,
                "edad": p.edad,
                "aporte_anual": float(p.aporte_anual),
                "saldo_estimado": float(p.saldo_estimado),
            }
            for p in proyecciones
        ]
    }


# ============================================
# ENDPOINT PARA COMPARAR SIMULACIONES
# ============================================

@router.post("/compare")
async def comparar_simulaciones(
    simulacion_ids: List[int],
    usuario_id: int,  # Obtener del token JWT
    db: AsyncSession = Depends(get_db)
):
    """
    Comparar múltiples simulaciones del usuario.
    
    Útil para que el usuario vea diferencias entre escenarios.
    """
    
    if len(simulacion_ids) > 5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Máximo 5 simulaciones para comparar"
        )
    
    result = await db.execute(
        select(SimulacionDB, PerfilInversionDB)
        .join(PerfilInversionDB, SimulacionDB.perfil_id == PerfilInversionDB.id)
        .where(SimulacionDB.id.in_(simulacion_ids))
        .where(SimulacionDB.usuario_id == usuario_id)
    )
    
    comparacion = []
    for sim, perfil in result.all():
        comparacion.append({
            "id": sim.id,
            "perfil": perfil.nombre,
            "capital_proyectado": float(sim.capital_proyectado) if sim.capital_proyectado else None,
            "total_aportado": float(sim.total_aportado) if sim.total_aportado else None,
            "rendimiento_estimado": float(sim.rendimiento_estimado) if sim.rendimiento_estimado else None,
            "rentabilidad_esperada": float(perfil.rentabilidad_esperada),
            "riesgo": float(perfil.volatilidad),
        })
    
    return {"simulaciones": comparacion}


# ============================================
# ENDPOINT PARA ESTADÍSTICAS DEL USUARIO
# ============================================

@router.get("/stats")
async def obtener_estadisticas(
    usuario_id: int,  # Obtener del token JWT
    db: AsyncSession = Depends(get_db)
):
    """
    Obtener estadísticas agregadas de las simulaciones del usuario.
    """
    from sqlalchemy import func
    
    # Contar simulaciones
    result = await db.execute(
        select(func.count(SimulacionDB.id))
        .where(SimulacionDB.usuario_id == usuario_id)
    )
    total_simulaciones = result.scalar()
    
    # Promedio de capital proyectado
    result = await db.execute(
        select(func.avg(SimulacionDB.capital_proyectado))
        .where(SimulacionDB.usuario_id == usuario_id)
    )
    promedio_capital = result.scalar()
    
    # Perfil más usado
    result = await db.execute(
        select(
            PerfilInversionDB.nombre,
            func.count(SimulacionDB.id).label('count')
        )
        .join(SimulacionDB, PerfilInversionDB.id == SimulacionDB.perfil_id)
        .where(SimulacionDB.usuario_id == usuario_id)
        .group_by(PerfilInversionDB.nombre)
        .order_by(func.count(SimulacionDB.id).desc())
        .limit(1)
    )
    perfil_favorito = result.first()
    
    return {
        "total_simulaciones": total_simulaciones,
        "promedio_capital_proyectado": float(promedio_capital) if promedio_capital else 0,
        "perfil_mas_usado": perfil_favorito[0] if perfil_favorito else None,
    }


# ============================================
# NOTA: INTEGRACIÓN CON AUTENTICACIÓN
# ============================================

"""
Para obtener el usuario_id del token JWT, debes crear una dependencia:

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt

security = HTTPBearer()

async def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> int:
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Token inválido")
        return int(user_id)
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Token inválido")

# Luego en tus endpoints:
@router.get("/history")
async def obtener_historial(
    current_user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    # Usar current_user_id en lugar de recibir usuario_id como parámetro
    ...
"""
