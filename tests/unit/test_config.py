"""Unit tests for typed settings."""

import pytest

from jarvis.config import ConfigError, load_settings

REQUIRED_ENV = {
    "TELEGRAM_BOT_TOKEN": "123456:unit-test-token-value",
    "TELEGRAM_OWNER_USER_ID": "424242",
    "DATABASE_URL": "postgresql://jarvis:unit-test-db-password@localhost:5432/jarvis",
}


@pytest.fixture
def required_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in (
        "TELEGRAM_BOT_TOKEN",
        "TELEGRAM_OWNER_USER_ID",
        "DATABASE_URL",
        "GROQ_API_KEY",
        "GOOGLE_APPLICATION_CREDENTIALS",
        "OPENAI_API_KEY",
        "ANTHROPIC_API_KEY",
        "VOYAGE_API_KEY",
        "CARTESIA_API_KEY",
        "OPENROUTER_API_KEY",
        "CONVERSATION_MODEL",
        "EMBEDDING_MODEL",
        "STT_MODEL",
        "TTS_PROVIDER",
        "TTS_VOICE",
        "TIMEZONE",
        "LANGUAGE",
        "LOG_LEVEL",
        "JARVIS_LIVE_TESTS",
    ):
        monkeypatch.delenv(key, raising=False)
    for key, value in REQUIRED_ENV.items():
        monkeypatch.setenv(key, value)


def test_defaults_when_optional_settings_are_absent(required_env: None) -> None:
    settings = load_settings(env_file=None)

    assert settings.timezone == "America/Sao_Paulo"
    assert settings.language == "pt"
    assert settings.log_level == "INFO"
    assert settings.stt_model == "whisper-large-v3-turbo"
    assert settings.tts_provider == "google"
    assert settings.tts_voice is None
    assert settings.conversation_model is None
    assert settings.embedding_model is None
    assert settings.jarvis_live_tests is False
    assert settings.groq_api_key is None


def test_timezone_default_is_sao_paulo(required_env: None) -> None:
    settings = load_settings(env_file=None)

    assert settings.timezone == "America/Sao_Paulo"


def test_explicit_timezone_overrides_default(
    required_env: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("TIMEZONE", "America/Manaus")

    settings = load_settings(env_file=None)

    assert settings.timezone == "America/Manaus"


def test_missing_required_fields_fail_fast(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in REQUIRED_ENV:
        monkeypatch.delenv(key, raising=False)

    with pytest.raises(ConfigError) as exc_info:
        load_settings(env_file=None)

    message = str(exc_info.value)
    assert "telegram_bot_token" in message
    assert "telegram_owner_user_id" in message
    assert "database_url" in message


def test_placeholder_required_values_are_rejected(
    required_env: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "replace-me")
    monkeypatch.setenv("DATABASE_URL", "postgresql://jarvis:replace-me@localhost:5432/jarvis")

    with pytest.raises(ConfigError) as exc_info:
        load_settings(env_file=None)

    message = str(exc_info.value)
    assert "telegram_bot_token" in message
    assert "database_url" in message
    assert "replace-me" not in message


def test_owner_user_id_must_be_positive(
    required_env: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("TELEGRAM_OWNER_USER_ID", "0")

    with pytest.raises(ConfigError) as exc_info:
        load_settings(env_file=None)

    assert "telegram_owner_user_id" in str(exc_info.value)


def test_error_messages_do_not_include_secret_values(
    required_env: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    secret_token = "123456:super-secret-telegram-token"
    secret_password = "super-secret-db-password"
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", secret_token)
    monkeypatch.setenv("TELEGRAM_OWNER_USER_ID", "not-a-number")
    monkeypatch.setenv(
        "DATABASE_URL",
        f"postgresql://jarvis:{secret_password}@localhost:5432/jarvis",
    )

    with pytest.raises(ConfigError) as exc_info:
        load_settings(env_file=None)

    message = str(exc_info.value)
    assert secret_token not in message
    assert secret_password not in message
    assert "telegram_owner_user_id" in message


def test_invalid_timezone_is_rejected(required_env: None, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TIMEZONE", "Not/A_Zone")

    with pytest.raises(ConfigError) as exc_info:
        load_settings(env_file=None)

    assert "timezone" in str(exc_info.value)
