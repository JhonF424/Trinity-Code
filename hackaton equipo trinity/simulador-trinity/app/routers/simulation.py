from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.engine.simulation import PROFILE_ASSUMPTIONS, build_simulation
from app.models.db_perfil_inversion import PerfilInversionDB
from app.models.db_simulacion import ProyeccionAnualDB, SimulacionDB
from app.models.db_models import UsuarioDB
from app.models.notificacion import (
    SimulationNotificationRequest,
    SimulationNotificationResponse,
)
from app.models.simulacion import ComparacionResponse, PerfilComparado, SimulacionResponse
from app.routers.auth import get_optional_current_user
from app.services.notification_service import (
    NotificationConfigurationError,
    NotificationDeliveryError,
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


async def _get_profile_from_db(profile: str, db: AsyncSession) -> PerfilInversionDB:
    result = await db.execute(
        select(PerfilInversionDB).where(func.lower(PerfilInversionDB.nombre) == profile)
    )
    profile_record = result.scalar_one_or_none()

    if profile_record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El perfil no existe en la base de datos.",
        )

    return profile_record


async def _persist_simulation(
    simulation: SimulacionResponse,
    user: UsuarioDB,
    profile_record: PerfilInversionDB,
    monthly_contribution: float,
    annual_increase: float,
    db: AsyncSession,
) -> None:
    simulation_record = SimulacionDB(
        usuario_id=user.id,
        perfil_id=profile_record.id,
        edad=simulation.edad_actual,
        horizonte=simulation.horizonte_anios,
        tipo_aporte="mensual",
        monto_aporte=monthly_contribution,
        incremento_anual_aporte=annual_increase,
        capital_proyectado=simulation.capital_proyectado,
        total_aportado=simulation.total_aportado,
        rendimiento_estimado=simulation.rendimiento_estimado,
        version_modelo="v1.0.0",
    )
    db.add(simulation_record)
    await db.flush()

    for projection in simulation.proyeccion_anual:
        db.add(
            ProyeccionAnualDB(
                simulacion_id=simulation_record.id,
                anio=projection.anio,
                edad=projection.edad,
                aporte_anual=projection.aporte_anual,
                saldo_estimado=projection.saldo_estimado,
            )
        )


@router.get("/estimate", response_model=SimulacionResponse)
async def estimate_simulation(
    current_age: int = Query(..., alias="currentAge", ge=18, le=80),
    retirement_age: int = Query(..., alias="retirementAge", ge=40, le=85),
    monthly_contribution: str = Query(..., alias="monthlyContribution"),
    annual_increase: float = Query(0, alias="annualIncrease", ge=0, le=20),
    profile: str = Query(..., alias="profile"),
    db: AsyncSession = Depends(get_db),
    current_user: UsuarioDB | None = Depends(get_optional_current_user),
) -> SimulacionResponse:
    if retirement_age <= current_age:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La edad de retiro debe ser mayor que la edad actual.",
        )

    normalized_profile = _normalize_profile(profile)
    parsed_monthly_contribution = _parse_money(monthly_contribution)

    simulation = build_simulation(
        current_age=current_age,
        retirement_age=retirement_age,
        monthly_contribution=parsed_monthly_contribution,
        annual_increase_pct=annual_increase,
        profile=normalized_profile,
    )

    if current_user is not None:
        profile_record = await _get_profile_from_db(normalized_profile, db)
        await _persist_simulation(
            simulation=simulation,
            user=current_user,
            profile_record=profile_record,
            monthly_contribution=parsed_monthly_contribution,
            annual_increase=annual_increase,
            db=db,
        )

    return simulation


@router.get("/compare", response_model=ComparacionResponse)
async def compare_profiles(
    current_age: int = Query(..., alias="currentAge", ge=18, le=80),
    retirement_age: int = Query(..., alias="retirementAge", ge=40, le=85),
    monthly_contribution: str = Query(..., alias="monthlyContribution"),
    annual_increase: float = Query(0, alias="annualIncrease", ge=0, le=20),
) -> ComparacionResponse:
    """Ejecuta la simulación para los 3 perfiles y devuelve el comparativo."""
    if retirement_age <= current_age:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La edad de retiro debe ser mayor que la edad actual.",
        )

    parsed_monthly_contribution = _parse_money(monthly_contribution)
    perfiles_comparados: list[PerfilComparado] = []

    for profile_key, assumptions in PROFILE_ASSUMPTIONS.items():
        sim = build_simulation(
            current_age=current_age,
            retirement_age=retirement_age,
            monthly_contribution=parsed_monthly_contribution,
            annual_increase_pct=annual_increase,
            profile=profile_key,
        )
        perfiles_comparados.append(
            PerfilComparado(
                perfil=profile_key,
                descripcion=assumptions["descripcion"],
                rentabilidad_anual_pct=assumptions["rentabilidad"],
                riesgo_anual_pct=assumptions["riesgo"],
                capital_proyectado=sim.capital_proyectado,
                total_aportado=sim.total_aportado,
                rendimiento_estimado=sim.rendimiento_estimado,
            )
        )

    return ComparacionResponse(
        edad_actual=current_age,
        edad_retiro=retirement_age,
        horizonte_anios=retirement_age - current_age,
        aporte_mensual=parsed_monthly_contribution,
        incremento_anual_aporte_pct=annual_increase,
        perfiles=perfiles_comparados,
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
    except NotificationDeliveryError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(error),
        ) from error
    except Exception as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="No fue posible enviar la notificacion por correo.",
        ) from error