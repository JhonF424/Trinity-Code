from app.models.simulacion import ProyeccionAnual, SimulacionResponse


PROFILE_ASSUMPTIONS = {
    "conservador": {
        "descripcion": "Prioriza estabilidad y menor volatilidad.",
        "rentabilidad": 6.0,
        "riesgo": 4.0,
    },
    "moderado": {
        "descripcion": "Balancea crecimiento y estabilidad.",
        "rentabilidad": 8.0,
        "riesgo": 7.0,
    },
    "agresivo": {
        "descripcion": "Busca mayor crecimiento con mas volatilidad.",
        "rentabilidad": 10.0,
        "riesgo": 11.0,
    },
}


def build_simulation(
    current_age: int,
    retirement_age: int,
    monthly_contribution: float,
    annual_increase_pct: float,
    profile: str,
) -> SimulacionResponse:
    assumptions = PROFILE_ASSUMPTIONS[profile]
    years = retirement_age - current_age
    monthly_rate = ((1 + (assumptions["rentabilidad"] / 100)) ** (1 / 12)) - 1
    increase_factor = 1 + (annual_increase_pct / 100)

    balance = 0.0
    total_contributed = 0.0
    current_monthly_contribution = monthly_contribution
    yearly_projection = []

    for year in range(1, years + 1):
        annual_contribution = 0.0

        for _ in range(12):
            balance = (balance * (1 + monthly_rate)) + current_monthly_contribution
            annual_contribution += current_monthly_contribution
            total_contributed += current_monthly_contribution

        yearly_projection.append(
            ProyeccionAnual(
                anio=year,
                edad=current_age + year,
                aporte_anual=round(annual_contribution, 2),
                saldo_estimado=round(balance, 2),
            )
        )
        current_monthly_contribution *= increase_factor

    return SimulacionResponse(
        perfil=profile,
        descripcion_perfil=assumptions["descripcion"],
        edad_actual=current_age,
        edad_retiro=retirement_age,
        horizonte_anios=years,
        aporte_mensual=round(monthly_contribution, 2),
        incremento_anual_aporte_pct=round(annual_increase_pct, 2),
        rentabilidad_estimada_anual_pct=assumptions["rentabilidad"],
        riesgo_estimado_anual_pct=assumptions["riesgo"],
        total_aportado=round(total_contributed, 2),
        capital_proyectado=round(balance, 2),
        rendimiento_estimado=round(balance - total_contributed, 2),
        proyeccion_anual=yearly_projection,
    )