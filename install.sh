#!/usr/bin/env bash
set -euo pipefail

PYTHON=${PYTHON:-python3}
VENV_DIR=".venv"

echo "=== Telegram Search MCP — Installer ==="
echo ""

if command -v uv &>/dev/null; then
    echo "uv detected — using uv for faster installation"
    echo ""

    if [ ! -d "$VENV_DIR" ]; then
        uv venv "$VENV_DIR"
        echo "Virtual environment created at $VENV_DIR ✓"
    else
        echo "Virtual environment already exists at $VENV_DIR ✓"
    fi

    uv pip install --quiet -e ".[pdf]"
    echo "Dependencies installed ✓"
else
    echo "uv not found — using pip/venv (install uv for faster installs: https://docs.astral.sh/uv/)"
    echo ""

    # Check Python version
    PY_VERSION=$($PYTHON -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
    PY_MAJOR=$(echo "$PY_VERSION" | cut -d. -f1)
    PY_MINOR=$(echo "$PY_VERSION" | cut -d. -f2)

    if [ "$PY_MAJOR" -lt 3 ] || { [ "$PY_MAJOR" -eq 3 ] && [ "$PY_MINOR" -lt 10 ]; }; then
        echo "ERROR: Python 3.10+ required (found $PY_VERSION)"
        exit 1
    fi
    echo "Python $PY_VERSION ✓"

    if [ ! -d "$VENV_DIR" ]; then
        $PYTHON -m venv "$VENV_DIR"
        echo "Virtual environment created at $VENV_DIR ✓"
    else
        echo "Virtual environment already exists at $VENV_DIR ✓"
    fi

    # shellcheck disable=SC1091
    source "$VENV_DIR/bin/activate"
    pip install --quiet --upgrade pip
    pip install --quiet -e ".[pdf]"
    echo "Dependencies installed ✓"
fi

echo ""
echo "=== Installation complete ==="
echo ""
echo "Next steps:"
echo ""
echo "  1. Get your API credentials at https://my.telegram.org/apps"
echo "     Then export them:"
echo ""
echo "       export TELEGRAM_API_ID=your_api_id"
echo "       export TELEGRAM_API_HASH=your_api_hash"
echo ""
echo "  2. Activate the virtual environment and log in:"
echo ""
echo "       source .venv/bin/activate"
echo "       python main.py --login"
echo ""
echo "  3. Run the MCP server:"
echo ""
echo "       python main.py           # stdio mode (for MCP clients)"
echo "       python main.py --sse     # SSE mode  (port 8000)"
echo "       python main.py --sse --port 9000"
echo ""
