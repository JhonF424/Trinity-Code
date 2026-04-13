from typing import Any

from pydantic import BaseModel, EmailStr, Field

from .simulacion import SimulacionResponse


class SimulationNotificationRequest(BaseModel):
    recipient_email: EmailStr = Field(..., description="Correo destino para la notificacion")
    recipient_name: str | None = Field(
        default=None,
        max_length=100,
        description="Nombre del destinatario",
    )
    subject: str | None = Field(
        default=None,
        max_length=200,
        description="Asunto opcional del correo",
    )
    message: str | None = Field(
        default=None,
        max_length=1000,
        description="Mensaje adicional opcional para incluir en el correo",
    )
    simulation: SimulacionResponse


class SimulationNotificationResponse(BaseModel):
    success: bool = True
    message: str
    provider: str = "mailtrap"
    sandbox: bool
    provider_response: dict[str, Any] | None = None