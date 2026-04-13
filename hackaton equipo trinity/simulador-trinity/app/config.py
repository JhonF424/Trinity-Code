import os
from functools import lru_cache

from dotenv import load_dotenv


load_dotenv()


def _parse_bool(value: str | None, default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


class Settings:
    def __init__(self) -> None:
        self.mailtrap_api_token = os.getenv("MAILTRAP_API_TOKEN", "")
        self.mailtrap_use_sandbox = _parse_bool(
            os.getenv("MAILTRAP_USE_SANDBOX"), default=True
        )
        self.mailtrap_inbox_id = os.getenv("MAILTRAP_INBOX_ID", "")
        self.mailtrap_sender_email = os.getenv("MAILTRAP_SENDER_EMAIL", "")
        self.mailtrap_sender_name = os.getenv(
            "MAILTRAP_SENDER_NAME", "Simulador Trinity"
        )

    @property
    def missing_mailtrap_fields(self) -> list[str]:
        missing_fields = []

        if not self.mailtrap_api_token:
            missing_fields.append("MAILTRAP_API_TOKEN")

        if not self.mailtrap_sender_email:
            missing_fields.append("MAILTRAP_SENDER_EMAIL")

        if self.mailtrap_use_sandbox and not self.mailtrap_inbox_id:
            missing_fields.append("MAILTRAP_INBOX_ID")

        return missing_fields

    @property
    def is_mailtrap_configured(self) -> bool:
        return not self.missing_mailtrap_fields


@lru_cache
def get_settings() -> Settings:
    return Settings()