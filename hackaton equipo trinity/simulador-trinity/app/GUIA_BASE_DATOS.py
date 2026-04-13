"""
GUÍA RÁPIDA: Cómo usar la base de datos en tus routers

1. IMPORTAR LAS DEPENDENCIAS
"""
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, insert, update, delete
from app.database import get_db
from app.models.db_models import UsuarioDB
from app.models.db_simulacion import SimulacionDB, ProyeccionAnualDB
from app.models.db_perfil_inversion import PerfilInversionDB

"""
2. USAR get_db COMO DEPENDENCIA EN TUS ENDPOINTS

async def mi_endpoint(db: AsyncSession = Depends(get_db)):
    # Tu código aquí
    pass


3. EJEMPLOS DE OPERACIONES CRUD

# ============================================
# SELECT - Consultar datos
# ============================================

# Obtener todos los registros
async def obtener_todos(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(UsuarioDB))
    usuarios = result.scalars().all()
    return usuarios

# Obtener un registro por ID
async def obtener_por_id(usuario_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(UsuarioDB).where(UsuarioDB.id == usuario_id)
    )
    usuario = result.scalar_one_or_none()
    return usuario

# Obtener con múltiples filtros
async def buscar_usuarios(email: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(UsuarioDB)
        .where(UsuarioDB.email == email)
        .where(UsuarioDB.is_active == True)
    )
    usuario = result.scalar_one_or_none()
    return usuario

# Obtener con JOIN
async def obtener_simulacion_con_perfil(sim_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(SimulacionDB, PerfilInversionDB)
        .join(PerfilInversionDB, SimulacionDB.perfil_id == PerfilInversionDB.id)
        .where(SimulacionDB.id == sim_id)
    )
    simulacion, perfil = result.first()
    return {"simulacion": simulacion, "perfil": perfil}


# ============================================
# INSERT - Crear registros
# ============================================

# Método 1: Usando objetos ORM
async def crear_usuario(email: str, nombre: str, password: str, db: AsyncSession = Depends(get_db)):
    nuevo_usuario = UsuarioDB(
        email=email,
        nombre=nombre,
        hashed_password=password,  # Recuerda hashear la contraseña
        is_active=True
    )
    db.add(nuevo_usuario)
    await db.flush()  # Para obtener el ID antes del commit
    await db.refresh(nuevo_usuario)  # Recargar el objeto con datos de la BD
    return nuevo_usuario

# Método 2: Usando insert statement
async def crear_usuario_v2(email: str, nombre: str, password: str, db: AsyncSession = Depends(get_db)):
    stmt = insert(UsuarioDB).values(
        email=email,
        nombre=nombre,
        hashed_password=password,
        is_active=True
    )
    result = await db.execute(stmt)
    await db.commit()
    return {"id": result.lastrowid}


# ============================================
# UPDATE - Actualizar registros
# ============================================

# Método 1: Cargar objeto y modificar
async def actualizar_usuario(usuario_id: int, nuevo_nombre: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(UsuarioDB).where(UsuarioDB.id == usuario_id)
    )
    usuario = result.scalar_one_or_none()
    
    if usuario:
        usuario.nombre = nuevo_nombre
        await db.flush()
        await db.refresh(usuario)
        return usuario
    return None

# Método 2: Usando update statement
async def actualizar_usuario_v2(usuario_id: int, nuevo_nombre: str, db: AsyncSession = Depends(get_db)):
    stmt = (
        update(UsuarioDB)
        .where(UsuarioDB.id == usuario_id)
        .values(nombre=nuevo_nombre)
    )
    await db.execute(stmt)
    return {"updated": True}


# ============================================
# DELETE - Eliminar registros
# ============================================

# Método 1: Cargar objeto y eliminar
async def eliminar_usuario(usuario_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(UsuarioDB).where(UsuarioDB.id == usuario_id)
    )
    usuario = result.scalar_one_or_none()
    
    if usuario:
        await db.delete(usuario)
        return {"deleted": True}
    return {"deleted": False}

# Método 2: Usando delete statement
async def eliminar_usuario_v2(usuario_id: int, db: AsyncSession = Depends(get_db)):
    stmt = delete(UsuarioDB).where(UsuarioDB.id == usuario_id)
    result = await db.execute(stmt)
    return {"deleted": result.rowcount > 0}


# ============================================
# TRANSACCIONES Y MANEJO DE ERRORES
# ============================================

from fastapi import HTTPException, status

async def crear_simulacion_completa(datos: dict, db: AsyncSession = Depends(get_db)):
    try:
        # Crear simulación
        simulacion = SimulacionDB(
            usuario_id=datos['usuario_id'],
            perfil_id=datos['perfil_id'],
            edad=datos['edad'],
            horizonte=datos['horizonte'],
            tipo_aporte=datos['tipo_aporte'],
            monto_aporte=datos['monto_aporte']
        )
        db.add(simulacion)
        await db.flush()
        
        # Crear proyecciones asociadas
        for proyeccion_data in datos['proyecciones']:
            proyeccion = ProyeccionAnualDB(
                simulacion_id=simulacion.id,
                anio=proyeccion_data['anio'],
                edad=proyeccion_data['edad'],
                aporte_anual=proyeccion_data['aporte_anual'],
                saldo_estimado=proyeccion_data['saldo_estimado']
            )
            db.add(proyeccion)
        
        await db.commit()
        await db.refresh(simulacion)
        return simulacion
        
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al crear simulación: {str(e)}"
        )


# ============================================
# PAGINACIÓN
# ============================================

async def listar_simulaciones_paginadas(
    skip: int = 0,
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(SimulacionDB)
        .offset(skip)
        .limit(limit)
        .order_by(SimulacionDB.created_at.desc())
    )
    simulaciones = result.scalars().all()
    return simulaciones


# ============================================
# AGREGACIONES Y FUNCIONES
# ============================================

from sqlalchemy import func

async def contar_simulaciones_por_usuario(usuario_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(func.count(SimulacionDB.id))
        .where(SimulacionDB.usuario_id == usuario_id)
    )
    count = result.scalar()
    return {"total": count}

async def calcular_promedio_capital_proyectado(usuario_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(func.avg(SimulacionDB.capital_proyectado))
        .where(SimulacionDB.usuario_id == usuario_id)
    )
    promedio = result.scalar()
    return {"promedio": promedio}


# ============================================
# NOTA IMPORTANTE SOBRE COMMITS
# ============================================

# La dependencia get_db ya maneja el commit automáticamente al final
# de cada request exitoso. Solo necesitas hacer commit manual si:
# 1. Necesitas el ID antes de terminar la función
# 2. Quieres controlar exactamente cuándo se guarda
# 3. Tienes múltiples operaciones que deben ser atómicas

# Si algo falla, get_db hace rollback automáticamente.
"""
