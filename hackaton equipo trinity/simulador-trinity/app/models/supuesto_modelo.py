from pydantic import BaseModel, Field
from typing import Literal

class SupuestoModelo(BaseModel):
    version: str = Field(..., description="Versión del modelo de supuestos")
    rentabilidad: float = Field(..., description="Rentabilidad estimada anual (%)")
    riesgo: float = Field(..., description="Riesgo estimado anual (%)")
