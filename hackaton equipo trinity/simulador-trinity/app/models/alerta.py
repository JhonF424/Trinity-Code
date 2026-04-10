from pydantic import BaseModel, Field
from typing import Literal
from datetime import datetime

class Alerta(BaseModel):
    tipo: Literal["recordatorio", "educacion", "actualizacion"] = Field(..., description="Tipo de alerta")
    mensaje: str = Field(..., description="Mensaje de la alerta")
    fecha_envio: datetime = Field(..., description="Fecha de envío de la alerta")
