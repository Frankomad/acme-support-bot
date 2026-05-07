#!/usr/bin/env bash
# One-shot bootstrap for acme-support-bot.
# Creates .venv, installs deps, copies .env, builds orders.db + customers.db.
set -euo pipefail
cd "$(dirname "$0")"

PY="${PYTHON:-python3}"

if [ ! -d .venv ]; then
  echo "[bootstrap] creating .venv with $PY"
  "$PY" -m venv .venv
fi

echo "[bootstrap] upgrading pip + installing project"
.venv/bin/pip install --upgrade pip >/dev/null
.venv/bin/pip install -e .

if [ ! -f .env ]; then
  echo "[bootstrap] writing .env (from .env.example) — fill in OPENAI_API_KEY"
  cp .env.example .env
fi

if [ ! -f "$HOME/.gmail-mcp/credentials.json" ]; then
  echo
  echo "[bootstrap] Gmail MCP not yet authenticated."
  echo "  npm install -g @gongrzhe/server-gmail-autoauth-mcp"
  echo "  npx @gongrzhe/server-gmail-autoauth-mcp auth"
  echo "  (run those before ./run.sh)"
fi

echo "[bootstrap] building databases"
.venv/bin/python setup_database.py

echo
echo "[bootstrap] done."
echo "  source .venv/bin/activate"
echo "  ./run.sh           # or: python main.py"
