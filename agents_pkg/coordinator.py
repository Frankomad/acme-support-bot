"""Coordinator agent: the user-facing AcmeBot. Delegates to three specialists via `as_tool`."""
from __future__ import annotations

from pathlib import Path

from agents import Agent

from agents_pkg.comms_agent import create_comms_agent
from agents_pkg.customers_agent import customers_agent
from agents_pkg.llm import model
from agents_pkg.orders_agent import orders_agent

ROOT = Path(__file__).resolve().parent.parent
COORDINATOR_PROMPT = (ROOT / "prompts" / "support.md").read_text()


def create_coordinator(gmail_server) -> Agent:
    comms_agent = create_comms_agent(gmail_server)
    return Agent(
        name="AcmeBotCoordinator",
        instructions=COORDINATOR_PROMPT,
        tools=[
            orders_agent.as_tool(
                tool_name="ask_orders_specialist",
                tool_description="Delegate an order or refund task. Pass a clear natural-language instruction.",
            ),
            customers_agent.as_tool(
                tool_name="ask_customers_specialist",
                tool_description="Delegate a customer profile / payment / loyalty task. Pass a clear natural-language instruction.",
            ),
            comms_agent.as_tool(
                tool_name="ask_comms_specialist",
                tool_description="Delegate an email (via Gmail MCP) / help-centre / escalation task. Pass a clear natural-language instruction.",
            ),
        ],
        model=model(),
    )
