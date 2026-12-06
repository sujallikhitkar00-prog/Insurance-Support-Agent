import re

ESCALATION_PATTERNS = [
    (r"\b(approve|approval|reject|rejection)\b.{0,35}\b(claim|insurance)\b", "Claim decision requested"),
    (r"\b(claim|my claim)\b.{0,35}\b(approve|approval|reject|status|settlement|pay out)\b", "Claim decision or status requested"),
    (r"\b(pay|payment|pay premium|collect payment|upi|card payment)\b", "Payment transaction requested"),
    (r"\b(change|update|modify|correct)\b.{0,45}\b(policy|nominee|address|vehicle|registration|insured details)\b", "Policy modification requested"),
    (r"\b(cancel|cancellation|activate|activation|renew my policy|renew it for me)\b", "Policy transaction requested"),
    (r"\b(human|agent|representative|customer care person)\b", "Customer requested human support"),
]

def detect_escalation(message: str):
    text = message.lower()
    for pattern, reason in ESCALATION_PATTERNS:
        if re.search(pattern, text):
            return True, reason
    # Simple transactional intent catch-all. AI/RAG handles non-transactional unknowns.
    if any(term in text for term in ["approve my claim", "change my policy", "make payment", "pay my premium"]):
        return True, "Transactional request"
    return False, ""

def safe_customer_reply(text: str):
    return text.replace("[ESCALATE_TO_HUMAN]", "").strip()
