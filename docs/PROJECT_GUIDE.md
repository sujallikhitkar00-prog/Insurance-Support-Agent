# Run in VS Code (Windows)

## 1. Requirements
- Python 3.10–3.12 recommended
- VS Code
- Gemini API key from Google AI Studio
- Optional Telegram bot token from @BotFather

## 2. Open folder
Extract the ZIP and open `insurance_support_agent_vscode` in VS Code.

## 3. Create virtual environment (PowerShell)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```
If PowerShell blocks activation, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 4. Configure secrets
Copy `.env.example` to `.env`, then set `GEMINI_API_KEY`.
Optional: set `TELEGRAM_BOT_TOKEN` and `TELEGRAM_SUPPORT_CHAT_ID`.
Do not share your `.env` file or commit it to GitHub.

## 5. Add sample PDF
Copy `docs/Insurance_Knowledge_Base_MVP_v1.pdf` into `knowledge_base/`.

## 6. Run
```powershell
python main.py
```
Open http://127.0.0.1:8000

## 7. Telegram (optional)
Create a bot using @BotFather, put its token in `.env`, restart the app, and message the bot.
To receive escalation alerts, add the bot to a private support group and configure that group's chat ID as `TELEGRAM_SUPPORT_CHAT_ID`.

## 8. Google Sheets (optional)
Create a Google Cloud service account, enable Google Sheets API and Google Drive API, download its JSON key as `service_account.json`, share the target spreadsheet with the service-account email, and set `GOOGLE_SHEETS_ID`.
Create tabs `Chat_Logs` and `Escalation_Tickets`. Use the first row headers from `docs/GOOGLE_SHEETS_SCHEMA.md`.
Local CSV logs are always written to `data/logs/` even if Google Sheets is not configured.

## 9. API endpoints
- `GET /health`
- `POST /api/chat` JSON: `{"message":"...","session_id":"demo-user"}`
- `POST /api/knowledge/upload` multipart PDF upload
- `POST /api/knowledge/reindex`
- `GET /api/knowledge`

## 10. Notes and limitations
- This is a local runnable Python implementation of the requested MVP, so it runs directly from VS Code. It implements orchestration in Python rather than requiring a separate n8n server.
- ChromaDB persists embeddings locally in `data/chroma`.
- Current chat memory is in-process memory and resets when the app restarts. Use Redis/Postgres for production persistence.
- Gemini embeddings are generated online; a Gemini API key and internet connection are required to index and query.
- Google Sheets integration is optional; local CSV logs work without it.
- The included PDF is fictional demo content, not real policy wording.
- Similarity threshold is conservative and should be calibrated against a real test set.
- For production: implement authentication for admin upload endpoints, role-based access, retention policy, robust rate limiting, audit trails, persistent per-user memory, verified-document approval workflow, and human ticket dashboard.
