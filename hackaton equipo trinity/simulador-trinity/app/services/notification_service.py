from html import escape

import mailtrap as mt

from app.config import get_settings
from app.models.notificacion import (
    SimulationNotificationRequest,
    SimulationNotificationResponse,
)


class NotificationConfigurationError(RuntimeError):
    pass


def _format_currency(value: float) -> str:
    formatted = f"{value:,.2f}"
    return f"COP {formatted}"


def _build_projection_rows(request: SimulationNotificationRequest) -> str:
    rows = []
    for projection in request.simulation.proyeccion_anual:
        rows.append(
            """
            <tr>
              <td>{anio}</td>
              <td>{edad}</td>
              <td>{aporte_anual}</td>
              <td>{saldo_estimado}</td>
            </tr>
            """.format(
                anio=projection.anio,
                edad=projection.edad,
                aporte_anual=escape(_format_currency(projection.aporte_anual)),
                saldo_estimado=escape(_format_currency(projection.saldo_estimado)),
            ).strip()
        )
    return "\n".join(rows)


def _build_html_summary(request: SimulationNotificationRequest) -> str:
    simulation = request.simulation
    recipient_name = escape(request.recipient_name or "cliente")
    optional_message = ""

    if request.message:
        optional_message = (
            f"<p style=\"margin:0 0 16px;color:#334155;\">{escape(request.message)}</p>"
        )

    return f"""
    <div style="background:#f8fafc;padding:24px;font-family:Arial,sans-serif;color:#0f172a;">
      <div style="max-width:720px;margin:0 auto;background:#ffffff;border-radius:16px;padding:32px;border:1px solid #e2e8f0;">
        <h1 style="margin:0 0 12px;color:#0033A0;font-size:24px;">Resumen de tu simulacion</h1>
        <p style="margin:0 0 16px;color:#334155;">Hola {recipient_name}, este es el resumen del escenario proyectado en Simulador Trinity.</p>
        {optional_message}
        <table style="width:100%;border-collapse:collapse;margin-bottom:24px;">
          <tr>
            <td style="padding:10px;border:1px solid #e2e8f0;font-weight:700;background:#eff6ff;">Perfil</td>
            <td style="padding:10px;border:1px solid #e2e8f0;">{escape(simulation.perfil.title())}</td>
          </tr>
          <tr>
            <td style="padding:10px;border:1px solid #e2e8f0;font-weight:700;background:#eff6ff;">Descripcion</td>
            <td style="padding:10px;border:1px solid #e2e8f0;">{escape(simulation.descripcion_perfil)}</td>
          </tr>
          <tr>
            <td style="padding:10px;border:1px solid #e2e8f0;font-weight:700;background:#eff6ff;">Edad actual / retiro</td>
            <td style="padding:10px;border:1px solid #e2e8f0;">{simulation.edad_actual} / {simulation.edad_retiro} anios</td>
          </tr>
          <tr>
            <td style="padding:10px;border:1px solid #e2e8f0;font-weight:700;background:#eff6ff;">Aporte mensual</td>
            <td style="padding:10px;border:1px solid #e2e8f0;">{escape(_format_currency(simulation.aporte_mensual))}</td>
          </tr>
          <tr>
            <td style="padding:10px;border:1px solid #e2e8f0;font-weight:700;background:#eff6ff;">Total aportado</td>
            <td style="padding:10px;border:1px solid #e2e8f0;">{escape(_format_currency(simulation.total_aportado))}</td>
          </tr>
          <tr>
            <td style="padding:10px;border:1px solid #e2e8f0;font-weight:700;background:#eff6ff;">Capital proyectado</td>
            <td style="padding:10px;border:1px solid #e2e8f0;">{escape(_format_currency(simulation.capital_proyectado))}</td>
          </tr>
          <tr>
            <td style="padding:10px;border:1px solid #e2e8f0;font-weight:700;background:#eff6ff;">Rendimiento estimado</td>
            <td style="padding:10px;border:1px solid #e2e8f0;">{escape(_format_currency(simulation.rendimiento_estimado))}</td>
          </tr>
        </table>

        <h2 style="margin:0 0 12px;color:#0f172a;font-size:18px;">Proyeccion anual</h2>
        <table style="width:100%;border-collapse:collapse;font-size:14px;">
          <thead>
            <tr style="background:#0033A0;color:#ffffff;">
              <th style="padding:10px;border:1px solid #dbeafe;text-align:left;">Anio</th>
              <th style="padding:10px;border:1px solid #dbeafe;text-align:left;">Edad</th>
              <th style="padding:10px;border:1px solid #dbeafe;text-align:left;">Aporte anual</th>
              <th style="padding:10px;border:1px solid #dbeafe;text-align:left;">Saldo estimado</th>
            </tr>
          </thead>
          <tbody>
            {_build_projection_rows(request)}
          </tbody>
        </table>
      </div>
    </div>
    """.strip()


def _build_text_summary(request: SimulationNotificationRequest) -> str:
    simulation = request.simulation
    lines = [
        "Resumen de simulacion - Simulador Trinity",
        f"Perfil: {simulation.perfil.title()}",
        f"Descripcion: {simulation.descripcion_perfil}",
        f"Edad actual: {simulation.edad_actual}",
        f"Edad de retiro: {simulation.edad_retiro}",
        f"Aporte mensual: {_format_currency(simulation.aporte_mensual)}",
        f"Total aportado: {_format_currency(simulation.total_aportado)}",
        f"Capital proyectado: {_format_currency(simulation.capital_proyectado)}",
        f"Rendimiento estimado: {_format_currency(simulation.rendimiento_estimado)}",
    ]

    if request.message:
        lines.extend(["", f"Mensaje adicional: {request.message}"])

    lines.extend(["", "Proyeccion anual:"])
    for projection in simulation.proyeccion_anual:
        lines.append(
            " - Anio {anio}: edad {edad}, aporte {aporte}, saldo {saldo}".format(
                anio=projection.anio,
                edad=projection.edad,
                aporte=_format_currency(projection.aporte_anual),
                saldo=_format_currency(projection.saldo_estimado),
            )
        )

    return "\n".join(lines)


def _normalize_provider_response(response: object) -> dict[str, object]:
    if isinstance(response, dict):
        return response

    if hasattr(response, "to_dict"):
        return response.to_dict()

    return {"detail": str(response)}


def send_simulation_summary_email(
    request: SimulationNotificationRequest,
) -> SimulationNotificationResponse:
    settings = get_settings()

    if not settings.is_mailtrap_configured:
        missing_fields = ", ".join(settings.missing_mailtrap_fields)
        raise NotificationConfigurationError(
            f"La configuracion de Mailtrap esta incompleta. Faltan: {missing_fields}."
        )

    client = mt.MailtrapClient(
        token=settings.mailtrap_api_token,
        sandbox=settings.mailtrap_use_sandbox,
        inbox_id=settings.mailtrap_inbox_id or None,
    )

    mail = mt.Mail(
        sender=mt.Address(
            email=settings.mailtrap_sender_email,
            name=settings.mailtrap_sender_name,
        ),
        to=[
            mt.Address(
                email=str(request.recipient_email),
                name=request.recipient_name,
            )
        ],
        subject=request.subject or "Resumen de simulacion de pension voluntaria",
        text=_build_text_summary(request),
        html=_build_html_summary(request),
    )

    response = client.send(mail)
    provider_response = _normalize_provider_response(response)

    return SimulationNotificationResponse(
        message="Notificacion enviada correctamente.",
        sandbox=settings.mailtrap_use_sandbox,
        provider_response=provider_response,
    )