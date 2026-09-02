from __future__ import annotations

from .client import ClientFactory


class AuthManager:
    """Handles first-time Telegram login using only Telethon (no mcp-telegram)."""

    def __init__(self, factory: ClientFactory) -> None:
        self._factory = factory

    async def login(self) -> None:
        client = self._factory.create()
        # client.start() handles code request + 2FA password prompts automatically.
        await client.start(phone=lambda: input("Phone number (+XXXXXXXXXXX): ").strip())
        try:
            me = await client.get_me()
            print(f"\nLogged in as: {me.first_name} (id={me.id})")
            print(f"Session saved to: {self._factory._config.session_path}.session")
        finally:
            await client.disconnect()
