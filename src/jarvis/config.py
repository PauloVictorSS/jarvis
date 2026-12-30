"""Typed settings loaded from environment variables."""

from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import Field, SecretStr, ValidationError, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PLACEHOLDER_VALUES = frozenset({"", "replace-me", "changeme", "placeholder"})
ALLOWED_LOG_LEVELS = frozenset({"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"})
POSTGRES_URL_PREFIXES = ("postgresql://", "postgres://")


class ConfigError(Exception):
    """Raised when settings are missing or invalid. The message never includes secret values."""


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
        case_sensitive=False,
    )

    telegram_bot_token: SecretStr
    telegram_owner_user_id: int = Field(gt=0)
    database_url: SecretStr

    groq_api_key: SecretStr | None = None
    google_application_credentials: str | None = None
    openai_api_key: SecretStr | None = None
    anthropic_api_key: SecretStr | None = None
    voyage_api_key: SecretStr | None = None
    cartesia_api_key: SecretStr | None = None
    openrouter_api_key: SecretStr | None = None

    conversation_model: str | None = None
    embedding_model: str | None = None
    stt_model: str = "whisper-large-v3-turbo"
    tts_provider: str = "google"
    tts_voice: str | None = None

    timezone: str = "America/Sao_Paulo"
    language: str = "pt"
    log_level: str = "INFO"
    jarvis_live_tests: bool = False

    @field_validator(
        "telegram_bot_token",
        "database_url",
        mode="before",
    )
    @classmethod
    def reject_blank_required_secret(cls, value: object) -> object:
        if value is None:
            return value
        text = _secret_text(value)
        if text is None or text.strip().lower() in PLACEHOLDER_VALUES:
            raise ValueError("must be set to a real value")
        return value

    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, value: SecretStr) -> SecretStr:
        url = value.get_secret_value()
        if not url.startswith(POSTGRES_URL_PREFIXES):
            raise ValueError("must be a PostgreSQL URL")
        if _database_password_is_placeholder(url):
            raise ValueError("must be set to a real value")
        return value

    @field_validator(
        "groq_api_key",
        "openai_api_key",
        "anthropic_api_key",
        "voyage_api_key",
        "cartesia_api_key",
        "openrouter_api_key",
        mode="before",
    )
    @classmethod
    def empty_optional_secret_to_none(cls, value: object) -> object:
        if value is None:
            return None
        text = _secret_text(value)
        if text is None or text.strip().lower() in PLACEHOLDER_VALUES:
            return None
        return value

    @field_validator(
        "google_application_credentials",
        "conversation_model",
        "embedding_model",
        "tts_voice",
        mode="before",
    )
    @classmethod
    def empty_optional_text_to_none(cls, value: object) -> object:
        if value is None:
            return None
        text = str(value).strip()
        if text.lower() in PLACEHOLDER_VALUES:
            return None
        return text

    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except ZoneInfoNotFoundError as exc:
            raise ValueError("must be a valid IANA timezone") from exc
        return value

    @field_validator("language")
    @classmethod
    def validate_language(cls, value: str) -> str:
        language = value.strip().lower()
        if not language:
            raise ValueError("must be a non-empty language code")
        return language

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, value: str) -> str:
        level = value.strip().upper()
        if level not in ALLOWED_LOG_LEVELS:
            raise ValueError("must be one of DEBUG, INFO, WARNING, ERROR, CRITICAL")
        return level


def load_settings(*, env_file: str | None = ".env") -> Settings:
    try:
        return Settings(_env_file=env_file)  # type: ignore[call-arg]
    except ValidationError as exc:
        raise ConfigError(_format_validation_error(exc)) from None


def _format_validation_error(exc: ValidationError) -> str:
    lines = ["Invalid Jarvis configuration:"]
    for error in exc.errors(include_url=False, include_input=False, include_context=False):
        location = ".".join(str(part) for part in error["loc"]) or "settings"
        lines.append(f"- {location}: {error['msg']}")
    return "\n".join(lines)


def _secret_text(value: object) -> str | None:
    if isinstance(value, SecretStr):
        return value.get_secret_value()
    if isinstance(value, str):
        return value
    return None


def _database_password_is_placeholder(url: str) -> bool:
    if "@" not in url or "://" not in url:
        return False
    credentials = url.split("://", maxsplit=1)[1].split("@", maxsplit=1)[0]
    if ":" not in credentials:
        return False
    password = credentials.split(":", maxsplit=1)[1]
    return password.strip().lower() in PLACEHOLDER_VALUES
