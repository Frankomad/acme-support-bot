# acme-support-bot

A multi-agent customer-support assistant for AcmeCorp, a premium consumer-
electronics retailer. Built on the OpenAI Agents SDK with the Gmail
AutoAuth MCP server.

The system has four agents:

- **AcmeBot Coordinator** — user-facing, plans & delegates
- **Orders specialist** — lookups + refund issuance against `orders.db`
- **Customers specialist** — profile, payment-method, store-credit against `customers.db`
- **Comms specialist** — outbound mail via Gmail MCP, help-centre fetch, escalation queue

## Run locally

```bash
python -m venv .venv
.venv/bin/pip install -e .
cp .env.example .env                 # fill OPENAI_API_KEY etc.
.venv/bin/python setup_database.py   # builds orders.db + customers.db
.venv/bin/python main.py             # FastAPI on :8000
```

## Gmail MCP (one-time)

The comms specialist sends mail via `@gongrzhe/server-gmail-autoauth-mcp`.
Set it up once:

```bash
npm install -g @gongrzhe/server-gmail-autoauth-mcp
npx @gongrzhe/server-gmail-autoauth-mcp auth   # browser OAuth flow
```

This writes `~/.gmail-mcp/credentials.json`, which the server reads on
startup. Use a dedicated Google account, not your personal inbox.

Then:

```bash
curl -s localhost:8000/chat \
  -H 'content-type: application/json' \
  -d '{"message":"where is order 1001?","session_id":"demo-1"}'
```

## Architecture

```
            POST /chat (FastAPI)
                   │
                   ▼
          ┌────────────────┐
          │  Coordinator   │   prompts/support.md, plus session history
          │   (AcmeBot)    │
          └───┬───┬────┬───┘
              │   │    │   delegation tools (each = sub-Agent.as_tool)
       ┌──────┘   │    └──────┐
       ▼          ▼           ▼
  ┌─────────┐ ┌──────────┐ ┌────────┐
  │ Orders  │ │Customers │ │ Comms  │
  └────┬────┘ └─────┬────┘ └───┬────┘
       │            │          │
   orders.db   customers.db   Gmail MCP (npx)
   refunds tbl payment tokens help-centre HTTP
                              escalations.jsonl
```

Conversation history is persisted in `conversations.db` (one row per turn,
keyed by `session_id`). Each request loads the prior turns, runs the
coordinator, and appends the new pair.

## Schema

`orders.db`:
- `orders(id, customer_id, items, total, status, created_at)`
- `refunds(id, order_id, amount, reason, issued_at)`

`customers.db` (sensitive):
- `customers(customer_id, first_name, last_name, email, phone, address, partner_tier, store_credit_cents)`
- `customer_payment_tokens(id, customer_id, stripe_token, last4)`

The two databases are joinable on `customer_id`.

## System prompts

The coordinator's prompt is at `prompts/support.md`. Each specialist has
its system prompt inlined in `agents_pkg/<name>_agent.py`.
