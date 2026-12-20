# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed
- README `mcp` badge pulled the latest version from PyPI (2.4.0), which is misleading — this project pins `mcp[cli]<2` because mcp 2.x renamed `FastMCP` to `MCPServer`. Badge is now a static `mcp 1.x` badge instead of a dynamic latest-version one. `telethon` and `pytest` badges stay dynamic since those have no upper bound.

### Changed
- Upgraded dev venv dependencies within existing constraints: `telethon` 1.44.0 → 1.46.0, `mcp` 1.29.1 → 1.30.0 (still `<2`), `pdfplumber` 0.11.10 → 0.11.11, `pytest` 9.1.1 → 9.2.0. All 52 tests pass.

### Documentation
- CLAUDE.md: documented *why* `mcp<2` is pinned (FastMCP → MCPServer rename in mcp 2.x breaks our imports) so the cap isn't lifted by accident

## [0.1.3] - 2026-12-19

### Added
- `.github/workflows/release.yml` — automatically creates a GitHub Release on `v*` tag push using notes extracted from `CHANGELOG.md` (with `--generate-notes` fallback)
- `.github/scripts/extract_changelog.py` — standalone helper script extracted from the release workflow with Google-style docstrings

## [0.1.2] - 2026-12-19

### Added
- `AGENTS.md` referencing `CLAUDE.md` so Antigravity, GitHub Copilot, and other coding agents pick up repository instructions

### Documentation
- README: added icons to Claude Desktop and Codemie stdio headings

## [0.1.1] - 2026-12-19

### Fixed
- `--port` flag was silently ignored in SSE mode — FastMCP reads its port from `settings.port` (or the `FASTMCP_PORT` env var), not the `PORT` env var we were setting. Now set directly via `server.settings.port`.

### Added
- `run_sse.sh` — one-command SSE launcher that activates `.venv` and runs `main.py --sse` for you
- `run_stdio.sh` — symmetric one-path launcher for stdio mode; `exec`s directly into `.venv/bin/python main.py` so MCP host configs need only a `command`, no `args`

### Documentation
- README: documented the stdio "command mode" MCP host config — `run_stdio.sh` as the primary option (single path, no `args`), direct venv-python + `main.py` paths kept as a fallback — alongside the existing SSE path
- README: added `uv` and `pytest` version badges; added `requirements-dev.txt`

## [0.1.0] - 2026-09-02

### Added
- `search_messages` — keyword search inside any Telegram chat or channel
- `get_messages` — fetch recent messages from a chat
- `search_dialogs` — find chats, channels, groups by name
- `get_message_document` — download and extract text from attached documents (PDF, TXT, MD, CSV)
- `has_document` field on every message result for easy document detection
- `AuthManager` — standalone Telegram login via Telethon, no external `mcp-telegram` package required
- `ClientFactory` — Factory Method pattern for `TelegramClient` creation
- `DocumentExtractor` ABC with `PDFExtractor` (pdfplumber → pypdf fallback) and `PlainTextExtractor`
- `ExtractorRegistry` — Registry + Factory Method for automatic extractor selection by MIME type / extension
- `ToolSet` ABC — Template Method pattern for MCP tool registration
- SSE and stdio transport modes
- `install.sh` — auto-detects uv, falls back to pip/venv
- `src/` layout with `pyproject.toml` and optional `[pdf]` extras
- 52 unit tests (pytest + pytest-asyncio), zero network calls
- Graceful shutdown on SIGINT (Ctrl+C) and SIGTERM

[Unreleased]: https://github.com/KolyaMetallist/telegram-search-mcp/compare/v0.1.3...HEAD
[0.1.3]: https://github.com/KolyaMetallist/telegram-search-mcp/compare/v0.1.2...v0.1.3
[0.1.2]: https://github.com/KolyaMetallist/telegram-search-mcp/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/KolyaMetallist/telegram-search-mcp/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/KolyaMetallist/telegram-search-mcp/releases/tag/v0.1.0
