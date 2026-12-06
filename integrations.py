import os, csv, logging
from pathlib import Path
from datetime import datetime, timezone

logger = logging.getLogger("insurance-agent.integrations")

CHAT_HEADERS = ["Timestamp","Session_ID","Channel","User_ID","Customer_Message","AI_Response","Escalation_Flag","Ticket_ID","Source_Documents"]
TICKET_HEADERS = ["Ticket_ID","Created_At","Session_ID","Channel","User_ID","Customer_Query","Escalation_Reason","Ticket_Status","Assigned_Agent","Resolution_Notes"]

def _append_csv(path: Path, headers, row):
    path.parent.mkdir(parents=True, exist_ok=True)
    exists = path.exists()
    with path.open("a", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=headers, extrasaction="ignore")
        if not exists:
            writer.writeheader()
        writer.writerow(row)

def log_chat(row, log_dir):
    _append_csv(Path(log_dir) / "Chat_Logs.csv", CHAT_HEADERS, row)

def create_ticket(ticket, log_dir):
    _append_csv(Path(log_dir) / "Escalation_Tickets.csv", TICKET_HEADERS, ticket)

def append_google_sheet(tab_name, row):
    spreadsheet_id = os.getenv("GOOGLE_SHEETS_ID", "").strip()
    credentials_file = os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", "service_account.json")
    if not spreadsheet_id or not Path(credentials_file).exists():
        return
    try:
        import gspread
        gc = gspread.service_account(filename=credentials_file)
        sh = gc.open_by_key(spreadsheet_id)
        ws = sh.worksheet(tab_name)
        # Preserve header order as present in sheet.
        headers = ws.row_values(1)
        ws.append_row([str(row.get(h, "")) for h in headers], value_input_option="USER_ENTERED")
    except Exception:
        logger.exception("Google Sheets append failed for tab %s; local CSV remains saved.", tab_name)

def send_telegram_alert(ticket):
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    support_chat_id = os.getenv("TELEGRAM_SUPPORT_CHAT_ID", "").strip()
    if not token or not support_chat_id:
        return
    try:
        import requests
        text = (
            "🚨 NEW INSURANCE SUPPORT TICKET\n"
            f"Ticket: {ticket['Ticket_ID']}\n"
            f"Customer: {ticket['User_ID'] or ticket['Session_ID']}\n"
            f"Query: {ticket['Customer_Query']}\n"
            f"Reason: {ticket['Escalation_Reason']}\n"
            "Status: OPEN"
        )
        requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": support_chat_id, "text": text},
            timeout=10
        ).raise_for_status()
    except Exception:
        logger.exception("Could not send human support alert")
