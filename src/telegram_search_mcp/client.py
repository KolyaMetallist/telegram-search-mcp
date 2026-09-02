from __future__ import annotations

from telethon import TelegramClient

from .config import Config


class ClientFactory:
    """Factory Method: creates configured TelegramClient instances."""

    def __init__(self, config: Config) -> None:
        self._config = config

    def create(self) -> TelegramClient:
        self._config.session_path.parent.mkdir(parents=True, exist_ok=True)
        return TelegramClient(
            str(self._config.session_path),
            self._config.api_id,
            self._config.api_hash,
        )
