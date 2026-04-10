from pydantic import BaseModel, Field
from typing import Literal

class Usuario(BaseModel):
    edad: int = Field(..., gt=0, description="Edad del usuario")
    horizonte: int = Field(..., gt=0, description="Años hasta el retiro o meta")
    tipo_aporte: Literal["mensual", "unico"] = Field(..., description="Tipo de aporte")
    monto_aporte: float = Field(..., gt=0, description="Monto del aporte")
    acepto_disclaimer: bool = Field(..., description="Aceptación del disclaimer obligatorio")
