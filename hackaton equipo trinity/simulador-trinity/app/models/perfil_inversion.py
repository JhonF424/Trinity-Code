from pydantic import BaseModel, Field
from typing import Literal

class PerfilInversion(BaseModel):
    nombre: Literal["conservador", "moderado", "agresivo"] = Field(..., description="Nombre del perfil de inversión")
    descripcion: str = Field(..., description="Descripción del perfil")
    # La composición y pesos no son editables por el usuario
