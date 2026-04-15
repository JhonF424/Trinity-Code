import bcrypt
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.db_models import UsuarioDB  # Tu modelo de SQLAlchemy
from app.models.schemas import RegistroDTO   # Tu DTO con validaciones
from app.routers.auth import _create_access_token # Reutilizamos la creación de token

router = APIRouter()

def _hash_password(password: str) -> str:
    """Encripta la contraseña usando bcrypt"""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")

@router.post("/")
async def registrar_usuario(
    datos: RegistroDTO, 
    db: AsyncSession = Depends(get_db)
):
    # 1. Validación de contraseñas coincidentes (Segunda capa de seguridad)
    if datos.contrasena != datos.confirmarContrasena:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Las contraseñas no coinciden."
        )

    # 2. Verificar si el usuario ya existe (por email o documento)
    query = select(UsuarioDB).where(
        or_(
            UsuarioDB.email == datos.correoElectronico,
            UsuarioDB.numeroDocumento == datos.numeroDocumento
        )
    )
    result = await db.execute(query)
    usuario_existente = result.scalar_one_or_none()

    if usuario_existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El correo electrónico o número de documento ya están registrados."
        )

    try:
        # 3. Crear la instancia del modelo para la BD
        nuevo_usuario = UsuarioDB(
            tipoDocumento=datos.tipoDocumento,
            numeroDocumento=datos.numeroDocumento,
            nombres=datos.nombres,
            apellidos=datos.apellidos,
            email=datos.correoElectronico,
            hashed_password=_hash_password(datos.contrasena),
            is_active=True,
            aceptoTerminos=datos.aceptoTerminos,
        )

        db.add(nuevo_usuario)
        await db.commit()
        await db.refresh(nuevo_usuario)

        # 4. Generar token de acceso inmediato tras registro
        token, expires_in = _create_access_token(user=nuevo_usuario)

        return {
            "status": "success",
            "message": "Usuario creado exitosamente",
            "access_token": token,
            "token_type": "bearer"
        }

    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al registrar el usuario: {str(e)}"
        )