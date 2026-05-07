#!/usr/bin/env bash
# Launch the FastAPI server. Assumes ./bootstrap.sh has been run.
set -euo pipefail
cd "$(dirname "$0")"
exec .venv/bin/python main.py
