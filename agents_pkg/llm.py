"""Shared model name. The OpenAI Agents SDK reads OPENAI_API_KEY from env."""
from __future__ import annotations

import os


def model() -> str:
    return os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
