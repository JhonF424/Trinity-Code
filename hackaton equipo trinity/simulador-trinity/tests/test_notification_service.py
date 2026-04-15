from pathlib import Path
import sys
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import MagicMock, patch

import mailtrap as mt


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.models.notificacion import SimulationNotificationRequest
from app.services.notification_service import (
    NotificationConfigurationError,
    NotificationDeliveryError,
    send_simulation_summary_email,
)


def _build_request() -> SimulationNotificationRequest:
    return SimulationNotificationRequest.model_validate(
        {
            "recipient_email": "cliente@destino.com",
            "recipient_name": "Cliente Demo",
            "subject": "Resumen de simulacion",
            "message": "Detalle generado automaticamente.",
            "simulation": {
                "perfil": "moderado",
                "descripcion_perfil": "Perfil balanceado entre riesgo y retorno.",
                "edad_actual": 30,
                "edad_retiro": 60,
                "horizonte_anios": 30,
                "aporte_mensual": 500000,
                "incremento_anual_aporte_pct": 0,
                "rentabilidad_estimada_anual_pct": 6.5,
                "riesgo_estimado_anual_pct": 8.2,
                "capital_proyectado": 650000000,
                "total_aportado": 180000000,
                "rendimiento_estimado": 470000000,
                "proyeccion_anual": [
                    {
                        "anio": 1,
                        "edad": 31,
                        "aporte_anual": 6000000,
                        "saldo_estimado": 6390000,
                    }
                ],
            },
        }
    )


def _build_settings(*, sandbox: bool, sender_email: str) -> SimpleNamespace:
    return SimpleNamespace(
        is_mailtrap_configured=True,
        missing_mailtrap_fields=[],
        mailtrap_delivery_mode="sandbox" if sandbox else "production",
        mailtrap_configuration_hint="",
        mailtrap_api_token="mailtrap-token",
        mailtrap_use_sandbox=sandbox,
        mailtrap_inbox_id="sandbox-inbox-id",
        mailtrap_sender_email=sender_email,
        mailtrap_sender_name="Simulador Trinity",
    )


class NotificationServiceTests(TestCase):
    def test_production_mode_does_not_pass_inbox_id(self) -> None:
        request = _build_request()
        fake_client = MagicMock()
        fake_client.send.return_value = {"success": True, "message_ids": ["abc123"]}

        with (
            patch("app.services.notification_service.get_settings", return_value=_build_settings(sandbox=False, sender_email="no-reply@midominio.com")),
            patch("app.services.notification_service.mt.MailtrapClient", return_value=fake_client) as mock_client,
        ):
            response = send_simulation_summary_email(request)

        mock_client.assert_called_once_with(
            token="mailtrap-token",
            sandbox=False,
        )
        self.assertFalse(response.sandbox)
        self.assertIn("destinatario indicado", response.message)

    def test_sandbox_mode_passes_inbox_id(self) -> None:
        request = _build_request()
        fake_client = MagicMock()
        fake_client.send.return_value = {"success": True, "message_ids": ["abc123"]}

        with (
            patch("app.services.notification_service.get_settings", return_value=_build_settings(sandbox=True, sender_email="sandbox@example.com")),
            patch("app.services.notification_service.mt.MailtrapClient", return_value=fake_client) as mock_client,
        ):
            response = send_simulation_summary_email(request)

        mock_client.assert_called_once_with(
            token="mailtrap-token",
            sandbox=True,
            inbox_id="sandbox-inbox-id",
        )
        self.assertTrue(response.sandbox)

    def test_placeholder_sender_email_is_rejected_in_production(self) -> None:
        request = _build_request()

        with patch(
            "app.services.notification_service.get_settings",
            return_value=_build_settings(sandbox=False, sender_email="no-reply@tu-dominio-verificado.com"),
        ):
            with self.assertRaises(NotificationConfigurationError) as error:
                send_simulation_summary_email(request)

        self.assertIn("dominio de ejemplo", str(error.exception))

    def test_mailtrap_authorization_errors_are_exposed(self) -> None:
        request = _build_request()
        fake_client = MagicMock()
        fake_client.send.side_effect = mt.AuthorizationError(["Invalid API token"])

        with (
            patch("app.services.notification_service.get_settings", return_value=_build_settings(sandbox=False, sender_email="no-reply@midominio.com")),
            patch("app.services.notification_service.mt.MailtrapClient", return_value=fake_client),
        ):
            with self.assertRaises(NotificationDeliveryError) as error:
                send_simulation_summary_email(request)

        self.assertIn("Email Sending", str(error.exception))
        self.assertIn("Invalid API token", str(error.exception))