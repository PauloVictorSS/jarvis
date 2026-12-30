"""Unit tests for process startup."""

import pytest

from jarvis.app import main
from jarvis.config import ConfigError, load_settings

REQUIRED_ENV = {
    "TELEGRAM_BOT_TOKEN": "123456:unit-test-token-value",
    "TELEGRAM_OWNER_USER_ID": "424242",
    "DATABASE_URL": "postgresql://jarvis:unit-test-db-password@localhost:5432/jarvis",
}


def test_main_reports_that_jarvis_is_not_fully_implemented(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    for key, value in REQUIRED_ENV.items():
        monkeypatch.setenv(key, value)
    monkeypatch.setattr("jarvis.app.load_settings", lambda: load_settings(env_file=None))

    exit_code = main()
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Jarvis loaded configuration." in captured.out
    assert "America/Sao_Paulo" in captured.out
    assert "Jarvis is not fully implemented yet." in captured.out
    assert REQUIRED_ENV["TELEGRAM_BOT_TOKEN"] not in captured.out
    assert "unit-test-db-password" not in captured.out


def test_main_fails_without_required_settings(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def fail_closed() -> None:
        raise ConfigError("Invalid Jarvis configuration:\n- telegram_bot_token: Field required")

    monkeypatch.setattr("jarvis.app.load_settings", fail_closed)

    exit_code = main()
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "Invalid Jarvis configuration:" in captured.out
    assert "telegram_bot_token" in captured.out
