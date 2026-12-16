from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse

from agent import run_turn
from tools import Session
import rag
from config import MODEL, PROVIDER

app = FastAPI(title="SupportPilot")


@app.get("/")
async def index():
    return FileResponse("index.html")

@app.get("/health")
async def health():
    chunks = rag.count()
    return {
        "status": "ok" if chunks > 0 else "degraded",
        "provider": PROVIDER,
        "model": MODEL,
        "kb_chunks": chunks,
    }


@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await ws.accept()
    session = Session()
    await ws.send_json({"type": "session", "id": session.id})

    async def send(payload: dict):
        await ws.send_json(payload)

    try:
        while True:
            data = await ws.receive_json()
            text = (data.get("text") or "").strip()
            if not text:
                continue

            if session.escalated:
                # Human handoff: forward to your agent dashboard (Redis pub/sub, etc.)
                await send(
                    {
                        "type": "status",
                        "text": f"Ticket {session.ticket_id}: a human agent will reply shortly.",
                    }
                )
                continue

            try:
                await run_turn(session, text, send)
            except Exception as e:
                await send({"type": "status", "text": f"Error: {e}"})
                await send({"type": "done"})
                continue

            if session.escalated:
                await send({"type": "escalated", "ticket_id": session.ticket_id})
    except WebSocketDisconnect:
        pass