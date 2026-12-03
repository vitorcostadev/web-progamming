#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

PYTHON="$PROJECT_DIR/.venv/bin/python"
if [[ ! -x "$PYTHON" ]]; then
    printf 'Python virtual environment not found at %s\n' "$PYTHON" >&2
    exit 1
fi

exec "$PYTHON" -m uvicorn src.server:app \
    --host "${HOST:-127.0.0.1}" \
    --port "${PORT:-8080}"
