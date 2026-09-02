from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

_DEFAULT_SESSION = Path.home() / ".local" / "state" / "telegram-search-mcp" / "session"


@dataclass(frozen=True)
class Config:
    api_id: int
    api_hash: str
    session_path: Path

    @classmethod
    def from_env(cls) -> "Config":
        api_id = os.environ.get("TELEGRAM_API_ID") or os.environ.get("API_ID", "")
        api_hash = os.environ.get("TELEGRAM_API_HASH") or os.environ.get("API_HASH", "")
        if not api_id or not api_hash:
            raise ValueError(
                "TELEGRAM_API_ID and TELEGRAM_API_HASH environment variables must be set. "
                "Get them at https://my.telegram.org/apps"
            )
        session_path = Path(
            os.environ.get("TELEGRAM_SESSION_PATH", str(_DEFAULT_SESSION))
        )
        try:
            api_id_int = int(api_id)
        except ValueError:
            raise ValueError(
                f"TELEGRAM_API_ID must be a number, got {api_id!r}. "
                "Check your environment variables."
            )
        return cls(api_id=api_id_int, api_hash=api_hash, session_path=session_path)
