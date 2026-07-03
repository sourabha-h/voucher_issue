import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class AppConfig:
    """Application settings loaded from .env."""

    telegram_bot_token: str
    admin_chat_id: Optional[int]
    smf_db_host: str
    smf_db_port: int
    smf_db_service_name: str
    smf_db_sid: str
    smf_db_username: str
    smf_db_password: str
    oracle_client_mode: str


def _optional_int(value: str) -> Optional[int]:
    if not value:
        return None
    return int(value)


def load_config() -> AppConfig:
    """Read all required configuration values from environment variables."""

    return AppConfig(
        telegram_bot_token=os.getenv("TELEGRAM_BOT_TOKEN", "").strip(),
        admin_chat_id=_optional_int(os.getenv("ADMIN_CHAT_ID", "").strip()),
        smf_db_host=os.getenv("SMF_DB_HOST", "").strip(),
        smf_db_port=int(os.getenv("SMF_DB_PORT", "1521").strip()),
        smf_db_service_name=os.getenv("SMF_DB_SERVICE_NAME", "").strip(),
        smf_db_sid=os.getenv("SMF_DB_SID", "").strip(),
        smf_db_username=os.getenv("SMF_DB_USERNAME", "").strip(),
        smf_db_password=os.getenv("SMF_DB_PASSWORD", "").strip(),
        oracle_client_mode=os.getenv("ORACLE_CLIENT_MODE", "thin").strip().lower(),
    )


def validate_config(config: AppConfig) -> None:
    """Fail fast if mandatory values are missing."""

    missing = []

    if not config.telegram_bot_token:
        missing.append("TELEGRAM_BOT_TOKEN")
    if not config.smf_db_host:
        missing.append("SMF_DB_HOST")
    if not config.smf_db_service_name and not config.smf_db_sid:
        missing.append("SMF_DB_SERVICE_NAME or SMF_DB_SID")
    if not config.smf_db_username:
        missing.append("SMF_DB_USERNAME")
    if not config.smf_db_password:
        missing.append("SMF_DB_PASSWORD")

    if missing:
        raise RuntimeError(f"Missing required .env values: {', '.join(missing)}")
