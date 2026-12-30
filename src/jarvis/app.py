"""Composition root for the Jarvis process."""

from jarvis.config import ConfigError, load_settings


def main() -> int:
    try:
        settings = load_settings()
    except ConfigError as exc:
        print(exc)
        return 1

    print("Jarvis loaded configuration.")
    print(f"Timezone: {settings.timezone}")
    print(f"Language: {settings.language}")
    print(f"Log level: {settings.log_level}")
    print("Jarvis is not fully implemented yet.")
    return 0
