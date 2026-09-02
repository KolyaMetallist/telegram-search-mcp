from __future__ import annotations

import argparse
import asyncio
import logging
import os
import signal
import sys


class _SuppressDiscoverWarning(logging.Filter):
    """Codemie sends 'server/discover' which is not in MCP 1.x spec.
    The mcp library logs 31 validation errors for each such request — suppress them."""
    def filter(self, record: logging.LogRecord) -> bool:
        return "Failed to validate request" not in record.getMessage()


def main() -> None:
    logging.basicConfig(level=logging.WARNING)
    logging.getLogger().addFilter(_SuppressDiscoverWarning())

    # SIGTERM (kill, terminal close, docker stop) → same clean shutdown as Ctrl+C.
    signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))

    parser = argparse.ArgumentParser(
        prog="telegram-search-mcp",
        description="MCP server for searching Telegram messages and documents.",
    )
    parser.add_argument("--login", action="store_true", help="Interactive Telegram login (run once)")
    parser.add_argument("--port",  type=int, default=8000,  help="SSE server port (default 8000)")
    parser.add_argument("--sse",   action="store_true",     help="Run as SSE server instead of stdio")
    args = parser.parse_args()

    from .config import Config
    try:
        config = Config.from_env()
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)

    if args.login:
        from .auth import AuthManager
        from .client import ClientFactory
        asyncio.run(AuthManager(ClientFactory(config)).login())
        return

    from .server import build_server
    server = build_server(config)

    try:
        if args.sse or args.port != 8000:
            os.environ["PORT"] = str(args.port)
            server.run(transport="sse")
        else:
            server.run(transport="stdio")
    except KeyboardInterrupt:
        print("\nServer stopped.", file=sys.stderr)
