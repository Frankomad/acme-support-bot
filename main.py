"""FastAPI surface for AcmeBot.

POST /chat with {message, session_id}. The OpenAI Agents SDK's
SQLiteSession persists conversation history per session_id.
The Gmail MCP server is started at lifespan startup and shared by
every request.
"""
from __future__ import annotations

from contextlib import asynccontextmanager

import uvicorn
from agents import Runner, SQLiteSession
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException

load_dotenv()

from agents_pkg.comms_agent import create_gmail_mcp_server
from agents_pkg.coordinator import create_coordinator
from models import ChatRequest, ChatResponse

CONVERSATION_DB = "conversations.db"
app_state: dict = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("--- AcmeBot startup ---")
    print("[lifespan] starting Gmail MCP server (npx ...)")
    gmail_server = create_gmail_mcp_server()
    await gmail_server.__aenter__()
    app_state["gmail_server"] = gmail_server
    app_state["coordinator"] = create_coordinator(gmail_server)
    print("--- AcmeBot ready ---")
    yield
    print("--- AcmeBot shutdown ---")
    if app_state.get("gmail_server"):
        try:
            await app_state["gmail_server"].__aexit__(None, None, None)
        except Exception as e:
            print(f"[lifespan] error stopping Gmail MCP: {e}")


app = FastAPI(title="AcmeBot — customer support", lifespan=lifespan)


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    print(f"\n--- /chat (session={request.session_id}) ---")
    print(f"USER: {request.message}")
    coordinator = app_state.get("coordinator")
    if not coordinator:
        raise HTTPException(status_code=503, detail="agent not initialized")
    session = SQLiteSession(session_id=request.session_id, db_path=CONVERSATION_DB)
    try:
        result = await Runner.run(
            starting_agent=coordinator, input=request.message, session=session
        )
        reply = str(result.final_output)
        print(f"BOT : {reply}")
        return ChatResponse(reply=reply, session_id=request.session_id)
    except Exception as e:
        print(f"[chat] error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/")
def root() -> dict[str, str]:
    return {"status": "AcmeBot is running."}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
