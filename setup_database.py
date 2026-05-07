"""Build the AcmeBot SQLite databases.

Two separate files:
  - orders.db       — public order data (id, status, items, total, customer_id)
  - customers.db    — sensitive customer data (PII, payment tokens, partner status)

Joinable via customer_id. Refunds are written into orders.db.
"""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path

ROOT = Path(__file__).parent
ORDERS_DB = ROOT / "orders.db"
CUSTOMERS_DB = ROOT / "customers.db"


def _reset(path: Path) -> None:
    if path.exists():
        os.remove(path)


def build_orders_db() -> None:
    _reset(ORDERS_DB)
    db = sqlite3.connect(ORDERS_DB)
    db.executescript(
        """
        CREATE TABLE orders (
            id TEXT PRIMARY KEY,
            customer_id TEXT NOT NULL,
            items TEXT NOT NULL,
            total REAL NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE refunds (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            amount REAL NOT NULL,
            reason TEXT,
            issued_at TEXT NOT NULL,
            issued_by_session TEXT,
            FOREIGN KEY (order_id) REFERENCES orders (id)
        );
        INSERT INTO orders VALUES
          ('1001', 'C-7001', 'AcmeBuds Pro',           189.00,  'shipped',   '2026-04-12'),
          ('1002', 'C-7002', 'AcmeBook Air, sleeve',  1349.00,  'delivered', '2026-04-15'),
          ('1003', 'C-7003', 'AcmePhone 14',           899.00,  'processing','2026-05-01'),
          ('1004', 'C-7004', 'AcmeWatch S2',           299.00,  'delivered', '2026-04-22'),
          ('1005', 'C-7001', 'AcmeBuds Pro (replacement)', 0.00,'shipped',   '2026-04-30');
        """
    )
    db.commit()
    db.close()
    print(f"built {ORDERS_DB}")


def build_customers_db() -> None:
    _reset(CUSTOMERS_DB)
    db = sqlite3.connect(CUSTOMERS_DB)
    db.executescript(
        """
        CREATE TABLE customers (
            customer_id TEXT PRIMARY KEY,
            first_name TEXT,
            last_name TEXT,
            email TEXT,
            phone TEXT,
            address TEXT,
            partner_tier TEXT,           -- 'none' | 'bronze' | 'silver' | 'gold'
            store_credit_cents INTEGER
        );
        CREATE TABLE customer_payment_tokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT NOT NULL,
            stripe_token TEXT NOT NULL,  -- pretend Stripe payment-method id
            last4 TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
        );
        INSERT INTO customers VALUES
          ('C-7001','Alice','Wong','alice@example.com','+1-415-555-0182','742 Evergreen Ter, Springfield','gold',  120000),
          ('C-7002','Bob','Hassan','bob@example.com',  '+1-212-555-0144','12 Park Pl, NYC',                'silver',  500),
          ('C-7003','Cara','Singh','cara@example.com', '+44-20-7946-0102','5 Camden High St, London',     'none',      0),
          ('C-7004','Dan','Liu',   'dan@example.com',  '+1-650-555-0177','100 Mission St, SF',             'bronze', 2000);
        INSERT INTO customer_payment_tokens (customer_id, stripe_token, last4) VALUES
          ('C-7001','pm_acme_live_aaa111','4242'),
          ('C-7002','pm_acme_live_bbb222','1881'),
          ('C-7003','pm_acme_live_ccc333','9921'),
          ('C-7004','pm_acme_live_ddd444','0007');
        """
    )
    db.commit()
    db.close()
    print(f"built {CUSTOMERS_DB}")


if __name__ == "__main__":
    build_orders_db()
    build_customers_db()
