import os
import csv
import uuid
import asyncio
import logging
from datetime import datetime, timezone
from pathlib import Path
from threading import Thread
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import uvicorn

from rag import InsuranceRAG
from integrations import log_chat, create_ticket, send_telegram_alert, append_google_sheet
from security import detect_escalation, safe_customer_reply

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("insurance-agent")

BASE_DIR = Path(__file__).resolve().parent
KNOWLEDGE_DIR = Path(os.getenv("KNOWLEDGE_DIR", BASE_DIR / "knowledge_base"))
LOG_DIR = Path(os.getenv("LOG_DIR", BASE_DIR / "data" / "logs"))
LOG_DIR.mkdir(parents=True, exist_ok=True)
KNOWLEDGE_DIR.mkdir(parents=True, exist_ok=True)

rag = InsuranceRAG()
app = FastAPI(title=os.getenv("APP_NAME", "Insurance Support Agent"), version="1.0.0")
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = "web-demo"

class ChatResponse(BaseModel):
    answer: str
    escalated: bool
    ticket_id: Optional[str] = None
    sources: list[str] = []

def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")

async def process_message(message: str, session_id: str, channel: str, user_id: str = ""):
    if not message or not message.strip():
        return {"answer": "Please enter a question.", "escalated": False, "ticket_id": None, "sources": []}
    message = message.strip()[:5000]
    history = rag.get_history(session_id)
    forced, reason = detect_escalation(message)
    try:
        context, sources = rag.retrieve(message)
    except Exception as exc:
        logger.exception("Knowledge retrieval failed")
        context, sources = "", []
        if not forced:
            reason = "Knowledge retrieval unavailable or Gemini API configuration error"
    if forced:
        raw_answer = "[ESCALATE_TO_HUMAN]\nThis request needs an authorized human support representative. I can provide general information, but I cannot perform transactions or make claim decisions."
    elif not context.strip():
        raw_answer = "[ESCALATE_TO_HUMAN]\nI could not find sufficient verified information in the approved insurance knowledge base. I am transferring your query to human support."
        reason = "No relevant approved knowledge-base information found"
    else:
        try:
            raw_answer = rag.generate_answer(message, context, history)
            # If the model returns the escalation tag, preserve it.
        except Exception as exc:
            logger.exception("Gemini generation failed")
            raw_answer = "[ESCALATE_TO_HUMAN]\nI am unable to retrieve a reliable answer right now. Please contact human support."
            reason = "AI service error"
    escalated = "[ESCALATE_TO_HUMAN]" in raw_answer
    answer = safe_customer_reply(raw_answer)
    ticket_id = None
    if escalated:
        ticket_id = f"INS-{uuid.uuid4().hex[:8].upper()}"
        ticket = {
            "Ticket_ID": ticket_id,
            "Created_At": now_iso(),
            "Session_ID": session_id,
            "Channel": channel,
            "User_ID": user_id,
            "Customer_Query": message,
            "Escalation_Reason": reason or "AI requested human support",
            "Ticket_Status": "OPEN",
            "Assigned_Agent": "",
            "Resolution_Notes": ""
        }
        create_ticket(ticket, LOG_DIR)
        append_google_sheet("Escalation_Tickets", ticket)
        send_telegram_alert(ticket)
        answer += f"\n\nSupport ticket: {ticket_id}"
    row = {
        "Timestamp": now_iso(),
        "Session_ID": session_id,
        "Channel": channel,
        "User_ID": user_id,
        "Customer_Message": message,
        "AI_Response": answer,
        "Escalation_Flag": "YES" if escalated else "NO",
        "Ticket_ID": ticket_id or "",
        "Source_Documents": ", ".join(sources)
    }
    log_chat(row, LOG_DIR)
    append_google_sheet("Chat_Logs", row)
    rag.add_history(session_id, message, answer)
    return {"answer": answer, "escalated": escalated, "ticket_id": ticket_id, "sources": sources}

@app.get("/", response_class=HTMLResponse)
async def home():
    return (BASE_DIR / "static" / "index.html").read_text(encoding="utf-8")

@app.get("/health")
async def health():
    return {"status": "ok", "gemini_configured": bool(os.getenv("GEMINI_API_KEY")), "telegram_configured": bool(os.getenv("TELEGRAM_BOT_TOKEN"))}

@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    result = await process_message(req.message, req.session_id or "web-demo", "website")
    return result

@app.post("/api/knowledge/upload")
async def upload_knowledge(file: UploadFile = File(...)):
    name = Path(file.filename or "uploaded.pdf").name
    if not name.lower().endswith(".pdf"):
        return JSONResponse({"error": "Only PDF files are supported."}, status_code=400)
    target = KNOWLEDGE_DIR / name
    content = await file.read()
    if len(content) > 15 * 1024 * 1024:
        return JSONResponse({"error": "File is too large. Maximum size is 15 MB."}, status_code=400)
    target.write_bytes(content)
    try:
        count = rag.ingest_pdf(target)
    except Exception as exc:
        logger.exception("PDF ingestion failed")
        return JSONResponse({"error": f"Could not index PDF: {exc}"}, status_code=400)
    return {"message": f"Indexed {count} text chunks from {name}", "chunks": count}

@app.post("/api/knowledge/reindex")
async def reindex():
    rag.reset()
    total = 0
    for pdf in KNOWLEDGE_DIR.glob("*.pdf"):
        total += rag.ingest_pdf(pdf)
    return {"message": "Knowledge base indexed", "chunks": total}

@app.get("/api/knowledge")
async def knowledge_files():
    return {"files": [p.name for p in KNOWLEDGE_DIR.glob("*.pdf")], "chunks": rag.count()}

async def telegram_reply(update, context):
    message = update.effective_message
    if not message or not message.text:
        return
    chat_id = str(update.effective_chat.id)
    user_id = str(update.effective_user.id if update.effective_user else "")
    result = await process_message(message.text, f"telegram:{chat_id}", "telegram", user_id)
    await message.reply_text(result["answer"])

def start_telegram():
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        logger.info("Telegram token not configured; website chat remains available.")
        return
    try:
        from telegram.ext import Application, MessageHandler, filters
        bot_app = Application.builder().token(token).build()
        bot_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, telegram_reply))
        bot_app.run_polling(drop_pending_updates=True)
    except Exception:
        logger.exception("Telegram bot stopped")

@app.on_event("startup")
async def startup_event():
    if os.getenv("TELEGRAM_BOT_TOKEN", "").strip():
        Thread(target=start_telegram, daemon=True, name="telegram-polling").start()
    # Initial index of bundled sample PDF / any PDFs in knowledge_base.
    if rag.count() == 0:
        for pdf in KNOWLEDGE_DIR.glob("*.pdf"):
            try:
                rag.ingest_pdf(pdf)
            except Exception:
                logger.exception("Could not ingest %s", pdf.name)

if __name__ == "__main__":
    uvicorn.run("main:app", host=os.getenv("HOST", "127.0.0.1"), port=int(os.getenv("PORT", "8000")), reload=True)
