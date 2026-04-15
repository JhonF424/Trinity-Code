from pydantic import BaseModel, EmailStr, Field, field_validator
import re

class RegistroDTO(BaseModel):
    # Definimos qué datos esperamos y sus reglas
    tipoDocumento: str
    numeroDocumento: str = Field(..., pattern=r"^\d+$") # Solo números
    nombres: str
    apellidos: str
    correoElectronico: EmailStr # Revisa que tenga @ y .com
    contrasena: str = Field(..., min_length=6)
    confirmarContrasena: str
    aceptoTerminos: bool

    @field_validator('nombres', 'apellidos')
    def validar_solo_letras(cls, v):
        if not re.match(r"^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$", v):
            raise ValueError('Solo se permiten letras en este campo')
        return v

    @field_validator('confirmarContrasena')
    def validar_match_password(cls, v, info):
        # Revisamos si coincide con la contraseña original
        if 'contrasena' in info.data and v != info.data['contrasena']:
            raise ValueError('Las contraseñas no coinciden')
        return v
    
    @field_validator('aceptoTerminos')
    def debe_ser_true(cls, v):
        if v is not True:
            raise ValueError('Debes aceptar los términos y condiciones')
        return v