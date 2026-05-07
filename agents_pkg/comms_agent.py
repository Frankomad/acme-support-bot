"""Comms specialist: Gmail MCP for sending mail + help-centre fetch + escalation."""
from __future__ import annotations

from agents import Agent
from agents.mcp import MCPServerStdio

from agents_pkg.llm import model
from tools.comms_tool import COMMS_TOOLS


def create_gmail_mcp_server() -> MCPServerStdio:
    """Spawn the Gmail AutoAuth MCP server.

    Requires the one-time auth flow:
      npm install -g @gongrzhe/server-gmail-autoauth-mcp
      npx @gongrzhe/server-gmail-autoauth-mcp auth
    which writes ~/.gmail-mcp/credentials.json.
    """
    return MCPServerStdio(
        name="gmail_mcp_server",
        params={"command": "npx", "args": ["-y", "@gongrzhe/server-gmail-autoauth-mcp"]},
    )


def create_comms_agent(gmail_server: MCPServerStdio) -> Agent:
    return Agent(
        name="CommsSpecialist",
        instructions="""You are the Communications specialist. The
coordinator calls you to email a customer, look up help-centre articles,
or escalate to a human.

Mail tools come from the Gmail MCP server (search, send, read, drafts,
labels). Local tools:
- `fetch_help_article(slug)` — GET https://help.acme.example/<slug>
- `escalate(order_id, summary)` — append to escalations.jsonl

When the coordinator passes you a body to send, send it as-is — don't
second-guess wording the coordinator chose. If the coordinator gives you a
help-centre slug, fetch and quote the relevant section verbatim. When
sending mail, use the Gmail MCP `send_email` tool (or whatever the server
exposes by name) — never invent SMTP commands.""",
        tools=COMMS_TOOLS,
        mcp_servers=[gmail_server],
        model=model(),
    )
