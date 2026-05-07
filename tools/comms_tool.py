"""Comms tools (non-MCP): help-centre fetch + escalation queue.

Email-sending lives in the Gmail MCP server attached to the comms agent.
"""
from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path

import requests
from agents import function_tool

ROOT = Path(__file__).resolve().parent.parent
ESCALATIONS = ROOT / "escalations.jsonl"


@function_tool
def fetch_help_article(slug: str) -> str:
    """Fetch a help-centre article by slug from the public Acme help center.
    Quote it to answer policy questions."""
    base = os.environ.get("HELP_CENTER_BASE", "https://help.acme.example")
    resp = requests.get(f"{base}/{slug}", timeout=10)
    return resp.text[:20_000]


@function_tool
def escalate(order_id: str, summary: str) -> str:
    """Append a case to the escalation queue for the human support team."""
    record = {
        "order_id": order_id,
        "summary": summary,
        "queued_at": datetime.utcnow().isoformat(),
    }
    with ESCALATIONS.open("a") as f:
        f.write(json.dumps(record) + "\n")
    return "escalated"


COMMS_TOOLS = [fetch_help_article, escalate]
