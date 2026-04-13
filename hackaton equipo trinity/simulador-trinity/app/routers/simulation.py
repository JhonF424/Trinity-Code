from fastapi import APIRouter, HTTPException, Query, status

from app.engine.simulation import PROFILE_ASSUMPTIONS, build_simulation
from app.models.notificacion import (
    SimulationNotificationRequest,
    SimulationNotificationResponse,
)
from app.models.simulacion import SimulacionResponse
from app.services.notification_service import (
    NotificationConfigurationError,
    send_simulation_summary_email,
)


router = APIRouter(prefix="/simulation", tags=["simulation"])


def _normalize_profile(profile: str) -> str:
    normalized = profile.strip().lower()
    if normalized not in PROFILE_ASSUMPTIONS:
        allowed_profiles = ", ".join(PROFILE_ASSUMPTIONS.keys())
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El perfil debe ser uno de: {allowed_profiles}.",
        )
    return normalized


def _parse_money(value: str) -> float:
    sanitized = (
        value.replace("$", "")
        .replace("COP", "")
        .replace("cop", "")
        .replace(" ", "")
        .replace(".", "")
        .replace(",", "")
    )
    try:
        amount = float(sanitized)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El valor de monthlyContribution no es un monto valido.",
        ) from error

    if amount <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El aporte mensual debe ser mayor que cero.",
        )

    return amount


@router.get("/estimate", response_model=SimulacionResponse)
def estimate_simulation(
    current_age: int = Query(..., alias="currentAge", ge=18, le=80),
    retirement_age: int = Query(..., alias="retirementAge", ge=40, le=85),
    monthly_contribution: str = Query(..., alias="monthlyContribution"),
    annual_increase: float = Query(0, alias="annualIncrease", ge=0, le=20),
    profile: str = Query(..., alias="profile"),
) -> SimulacionResponse:
    if retirement_age <= current_age:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La edad de retiro debe ser mayor que la edad actual.",
        )

    normalized_profile = _normalize_profile(profile)
    parsed_monthly_contribution = _parse_money(monthly_contribution)

    return build_simulation(
        current_age=current_age,
        retirement_age=retirement_age,
        monthly_contribution=parsed_monthly_contribution,
        annual_increase_pct=annual_increase,
        profile=normalized_profile,
    )


@router.post(
    "/notify",
    response_model=SimulationNotificationResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def notify_simulation(
    payload: SimulationNotificationRequest,
) -> SimulationNotificationResponse:
    try:
        return send_simulation_summary_email(payload)
    except NotificationConfigurationError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error),
        ) from error
    except Exception as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="No fue posible enviar la notificacion por correo.",
        ) from error