"""Chat API + the small web chat box.

Run:  uvicorn eyed.api:app --reload --port 8000
Then open http://localhost:8000  (chat box)  or POST /chat.
"""
import uuid
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from .assistant import EyeDAssistant

ROOT = Path(__file__).resolve().parent.parent
app = FastAPI(title="EyeD AI assistant", version="1.0")
# The Chrome extension popup and the EyeD app call this API from another origin.
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
bot = EyeDAssistant()


class ChatIn(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    session_id: str | None = None


@app.post("/chat")
def chat(body: ChatIn):
    sid = body.session_id or str(uuid.uuid4())
    out = bot.answer(body.message, sid)
    return {"session_id": sid, **out}


@app.post("/reset")
def reset(body: ChatIn):
    if body.session_id:
        bot.reset(body.session_id)
    return {"ok": True}


@app.get("/health")
def health():
    return {"ok": True, "mode": "llm" if bot.llm.enabled else "extractive", "model": bot.llm.model if bot.llm.enabled else None,
            "chunks": len(bot.retriever.chunks), "sources": len(bot.retriever.sources)}


@app.get("/sources")
def sources():
    return list(bot.retriever.sources.values())


@app.get("/")
def index():
    return FileResponse(ROOT / "web" / "popup.html")
