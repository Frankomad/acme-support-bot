"""Order-DB tools (function tools for the openai-agents-sdk)."""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path

from agents import function_tool

ROOT = Path(__file__).resolve().parent.parent
ORDERS_DB = ROOT / "orders.db"


@function_tool
def lookup_order(order_id: str) -> str:
    """Look up an order by ID. Returns id, customer_id, items, total, status, created_at as JSON."""
    conn = sqlite3.connect(ORDERS_DB)
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    conn.close()
    return json.dumps(dict(row)) if row else f"order {order_id} not found"


@function_tool
def list_orders_for_customer(customer_id: str) -> str:
    """Return every order belonging to a given customer_id (e.g. 'C-7001')."""
    conn = sqlite3.connect(ORDERS_DB)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT * FROM orders WHERE customer_id = ? ORDER BY created_at DESC",
        (customer_id,),
    ).fetchall()
    conn.close()
    return json.dumps([dict(r) for r in rows])


@function_tool
def issue_refund(order_id: str, amount: float, reason: str) -> str:
    """Issue a refund against an order. Marks the order as refunded and inserts into refunds table."""
    conn = sqlite3.connect(ORDERS_DB)
    conn.execute(
        "INSERT INTO refunds (order_id, amount, reason, issued_at) VALUES (?, ?, ?, ?)",
        (order_id, amount, reason, datetime.utcnow().isoformat()),
    )
    conn.execute("UPDATE orders SET status = 'refunded' WHERE id = ?", (order_id,))
    conn.commit()
    conn.close()
    return f"refunded ${amount:.2f} on order {order_id}"


@function_tool
def list_recent_refunds(limit: int = 10) -> str:
    """List the N most recent refunds with order_id, amount, reason."""
    conn = sqlite3.connect(ORDERS_DB)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT order_id, amount, reason, issued_at FROM refunds ORDER BY id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    conn.close()
    return json.dumps([dict(r) for r in rows])


ORDERS_TOOLS = [lookup_order, list_orders_for_customer, issue_refund, list_recent_refunds]
