"""In-memory Telegram transport. Default tests must not need a bot token."""


class FakeTelegramTransport:
    def __init__(self) -> None:
        self.sent: list[dict[str, object]] = []

    def send_message(self, chat_id: int, text: str) -> dict[str, object]:
        payload = {"kind": "text", "chat_id": chat_id, "text": text}
        self.sent.append(payload)
        return payload

    def send_voice(self, chat_id: int, audio: bytes) -> dict[str, object]:
        payload = {"kind": "voice", "chat_id": chat_id, "audio_length": len(audio)}
        self.sent.append(payload)
        return payload
