import os
from functools import lru_cache

from dotenv import load_dotenv


load_dotenv()


def _parse_bool(value: str | None, default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _get_env(*names: str, default: str = "") -> str:
    for name in names:
        value = os.getenv(name)
        if value:
            return value
    return default


class Settings:
    def __init__(self) -> None:
        self.mailtrap_api_token = _get_env("MAILTRAP_API_TOKEN", "MAILTRAP_API_KEY")
        self.mailtrap_use_sandbox = _parse_bool(
            os.getenv("MAILTRAP_USE_SANDBOX"), default=False
        )
        self.mailtrap_inbox_id = _get_env("MAILTRAP_INBOX_ID")
        self.mailtrap_sender_email = _get_env("MAILTRAP_SENDER_EMAIL")
        self.mailtrap_sender_name = _get_env(
            "MAILTRAP_SENDER_NAME", default="Simulador Trinity"
        )

    @property
    def mailtrap_delivery_mode(self) -> str:
        return "sandbox" if self.mailtrap_use_sandbox else "production"

    @property
    def missing_mailtrap_fields(self) -> list[str]:
        missing_fields = []

        if not self.mailtrap_api_token:
            missing_fields.append("MAILTRAP_API_TOKEN o MAILTRAP_API_KEY")

        if not self.mailtrap_sender_email:
            missing_fields.append("MAILTRAP_SENDER_EMAIL")

        if self.mailtrap_use_sandbox and not self.mailtrap_inbox_id:
            missing_fields.append("MAILTRAP_INBOX_ID")

        return missing_fields

    @property
    def mailtrap_configuration_hint(self) -> str:
        if self.mailtrap_use_sandbox:
            return (
                "Configura MAILTRAP_INBOX_ID con el ID del inbox de pruebas."
            )

        return (
            "Para entrega real en Mailtrap debes usar un API token de Email Sending, "
            "un dominio verificado y un MAILTRAP_SENDER_EMAIL perteneciente a ese dominio."
        )

    @property
    def is_mailtrap_configured(self) -> bool:
        return not self.missing_mailtrap_fields


@lru_cache
def get_settings() -> Settings:
    return Settings()