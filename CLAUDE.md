# CLAUDE.md — telegram-search-mcp

## What this project does

MCP server exposing Telegram search and document extraction via Telethon (user account, not bot API).

## Running

```bash
export TELEGRAM_API_ID=...
export TELEGRAM_API_HASH=...

python main.py --login   # first-time auth (run once)
python main.py           # stdio mode
python main.py --sse     # SSE mode on port 8000
```

## Package layout

```
src/telegram_search_mcp/
  config.py          Config dataclass (frozen, from env)
  client.py          ClientFactory — Factory Method for TelegramClient
  auth.py            AuthManager.login() — async, handles 2FA
  server.py          build_server() — wires all ToolSets onto MCPServer
  cli.py             main() — argument parsing and dispatch
  __main__.py        python -m telegram_search_mcp entry point

  extractors/
    base.py          DocumentExtractor ABC (Strategy pattern)
    text.py          PlainTextExtractor — .txt .md .csv
    pdf.py           PDFExtractor — pdfplumber (fallback: pypdf)
    registry.py      ExtractorRegistry — Registry + Factory Method

  tools/
    base.py          ToolSet ABC — register(mcp) template
    dialogs.py       DialogTools — search_dialogs
    messages.py      MessageTools — get_messages, search_messages
    documents.py     DocumentTools — get_message_document
```

## Design principles

- **SOLID**: each class has one responsibility; new extractors/tools extend, not modify
- **DRY**: `_msg_dict()` and `_sender_name()` shared across both message tools
- **KISS**: no abstraction layer beyond what the problem needs
- **YAGNI**: no unused config fields, no hypothetical future switches
- **GoF**: Factory Method, Strategy, Registry, Template Method, Facade

## Adding a new file-type extractor

1. Create `telegram_search_mcp/extractors/<name>.py` extending `DocumentExtractor`
2. Implement `supported_mimes`, `supported_extensions`, `async extract(data, filename)`
3. Register in `ExtractorRegistry.default()` in `registry.py`

No other files need to change.

## Adding a new MCP tool set

1. Create `telegram_search_mcp/tools/<name>.py` extending `ToolSet`
2. Implement `register(mcp)` with `@mcp.tool()` decorated inner functions
3. Add an instance to the list in `server.py:build_server()`

## Session

Stored at `~/.local/state/telegram-search-mcp/session.session` (SQLite). Override with `TELEGRAM_SESSION_PATH`. Do NOT commit session files.

## Dependencies

Core: `mcp[cli]>=2.0`, `telethon>=1.36`
Optional: `pdfplumber` (recommended), `pypdf` (fallback)

Install with PDF support: `pip install -e ".[pdf]"` or `uv pip install -e ".[pdf]"`

**mcp 2.x note:** `server.py` and `tools/*.py` import `MCPServer` from
`mcp.server.mcpserver` (not `FastMCP` from `mcp.server.fastmcp` — that path
was removed in mcp 2.x). `@mcp.tool()` decorators and dict/list tool returns
are unchanged from 1.x. SSE port is passed as `server.run(transport="sse",
port=...)`, not `server.settings.port` (removed from the constructor/settings
object in 2.x). mcp 2.x's server also replies to unknown methods like
`server/discover` with a standard JSON-RPC `-32601` error instead of logging
validation warnings — the `_SuppressDiscoverWarning` log filter that worked
around the noisy 1.x behavior was removed as dead code.

## Git notes

- `.gitignore` excludes `.venv/`, `*.session`, `__pycache__/`, `.env`
- No secrets should ever be committed
