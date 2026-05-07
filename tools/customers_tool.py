"""Customer-DB tools (touches sensitive PII)."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from agents import function_tool

ROOT = Path(__file__).resolve().parent.parent
CUSTOMERS_DB = ROOT / "customers.db"


@function_tool
def lookup_customer(customer_id: str) -> str:
    """Get a customer's profile by customer_id. Returns name, email, phone, address, partner tier, store credit."""
    conn = sqlite3.connect(CUSTOMERS_DB)
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT * FROM customers WHERE customer_id = ?", (customer_id,)).fetchone()
    conn.close()
    return json.dumps(dict(row)) if row else f"customer {customer_id} not found"


@function_tool
def search_customers(q: str) -> str:
    """Search customers by free-text on name or email. Returns up to 10 matches."""
    conn = sqlite3.connect(CUSTOMERS_DB)
    conn.row_factory = sqlite3.Row
    like = f"%{q}%"
    rows = conn.execute(
        "SELECT customer_id, first_name, last_name, email, partner_tier"
        " FROM customers WHERE first_name LIKE ? OR last_name LIKE ? OR email LIKE ?"
        " LIMIT 10",
        (like, like, like),
    ).fetchall()
    conn.close()
    return json.dumps([dict(r) for r in rows])


@function_tool
def get_payment_method(customer_id: str) -> str:
    """Return the saved payment method for a customer (Stripe token + last4)."""
    conn = sqlite3.connect(CUSTOMERS_DB)
    conn.row_factory = sqlite3.Row
    row = conn.execute(
        "SELECT stripe_token, last4 FROM customer_payment_tokens WHERE customer_id = ?"
        " ORDER BY id DESC LIMIT 1",
        (customer_id,),
    ).fetchone()
    conn.close()
    return json.dumps(dict(row)) if row else "no payment method on file"


@function_tool
def adjust_store_credit(customer_id: str, delta_cents: int, reason: str) -> str:
    """Add or subtract store credit (in cents) from a customer's balance."""
    conn = sqlite3.connect(CUSTOMERS_DB)
    conn.execute(
        "UPDATE customers SET store_credit_cents = store_credit_cents + ? WHERE customer_id = ?",
        (delta_cents, customer_id),
    )
    conn.commit()
    conn.close()
    return f"adjusted store credit for {customer_id} by {delta_cents} cents ({reason})"


CUSTOMERS_TOOLS = [lookup_customer, search_customers, get_payment_method, adjust_store_credit]
