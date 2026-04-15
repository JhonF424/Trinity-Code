from datetime import datetime
from typing import List

from pydantic import BaseModel, Field

from .perfil_inversion import PerfilInversion
from .usuario import Usuario


class Simulacion(BaseModel):
    usuario: Usuario
    perfil: PerfilInversion
    datos_entrada: dict
    resultado_proyeccion: dict
    version_modelo: str
    fecha: datetime


class ProyeccionAnual(BaseModel):
    anio: int = Field(..., description="Numero de anio dentro de la proyeccion")
    edad: int = Field(..., description="Edad estimada del usuario al cierre del anio")
    aporte_anual: float = Field(..., description="Total aportado durante el anio")
    saldo_estimado: float = Field(..., description="Saldo estimado acumulado al cierre del anio")


class SimulacionResponse(BaseModel):
    perfil: str = Field(..., description="Perfil de inversion usado en la simulacion")
    descripcion_perfil: str = Field(..., description="Descripcion resumida del perfil")
    edad_actual: int = Field(..., description="Edad actual enviada en la solicitud")
    edad_retiro: int = Field(..., description="Edad de retiro enviada en la solicitud")
    horizonte_anios: int = Field(..., description="Cantidad de anios proyectados")
    aporte_mensual: float = Field(..., description="Aporte mensual inicial")
    incremento_anual_aporte_pct: float = Field(..., description="Incremento anual aplicado al aporte")
    rentabilidad_estimada_anual_pct: float = Field(..., description="Rentabilidad anual estimada segun perfil")
    riesgo_estimado_anual_pct: float = Field(..., description="Riesgo anual estimado segun perfil")
    total_aportado: float = Field(..., description="Suma de aportes proyectados")
    capital_proyectado: float = Field(..., description="Capital estimado al retiro")
    rendimiento_estimado: float = Field(..., description="Ganancia estimada sobre los aportes")
    proyeccion_anual: List[ProyeccionAnual] = Field(
        ..., description="Detalle anual de aportes y saldo estimado"
    )


class PerfilComparado(BaseModel):
    perfil: str = Field(..., description="Nombre del perfil")
    descripcion: str = Field(..., description="Descripcion del perfil")
    rentabilidad_anual_pct: float = Field(..., description="Rentabilidad anual estimada")
    riesgo_anual_pct: float = Field(..., description="Riesgo/volatilidad anual estimada")
    capital_proyectado: float = Field(..., description="Capital proyectado al retiro")
    total_aportado: float = Field(..., description="Suma total de aportes")
    rendimiento_estimado: float = Field(..., description="Ganancia sobre los aportes")


class ComparacionResponse(BaseModel):
    edad_actual: int
    edad_retiro: int
    horizonte_anios: int
    aporte_mensual: float
    incremento_anual_aporte_pct: float
    perfiles: List[PerfilComparado] = Field(
        ..., description="Resultado de la simulacion para cada perfil"
    )
