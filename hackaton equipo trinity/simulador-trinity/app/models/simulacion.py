from pydantic import BaseModel, Field
from datetime import datetime
from .usuario import Usuario
from .perfil_inversion import PerfilInversion
from .supuesto_modelo import SupuestoModelo

class Simulacion(BaseModel):
    usuario: Usuario
    perfil: PerfilInversion
    datos_entrada: dict
    resultado_proyeccion: dict
    version_modelo: str
    fecha: datetime
