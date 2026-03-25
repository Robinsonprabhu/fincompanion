from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from companion_backend.db import fetch_recent_history, init_db, record_transactions, save_chat_history
from companion_backend.language import translate_if_needed
from companion_backend.schemas import ChatRequest

from companion_backend.agents.registry import get_agent
from companion_backend.agents.base import AgentOutput


def detect_agent(message: str) -> str:
    text = (message or "").lower()

    # Scam / fraud
    scam_markers = [
        "bit.ly",
        "tinyurl",
        "t.co",
        "claim",
        "prize",
        "winner",
        "otp",
        "kyc",
        "account block",
        "act now",
        "urgent",
        "pin",
        "atm",
        "password",
        "share otp",
    ]
    if any(m in text for m in scam_markers) or ("link" in text and "safe" in text):
        return "riskguard"

    # EMI / loans / insurance education
    if any(k in text for k in ["emi", "loan", "interest", "rd", "fd", "insurance"]):
        return "education"

    # Budgeting
    if any(k in text for k in ["budget", "income", "expense", "save", "saving", "needs", "wants", "50-30-20"]):
        return "budget"

    # Merchant check
    if any(k in text for k in ["merchant", "buyer", "seller", "customer", "shop", "vendor", "supplier"]):
        return "merchant"

    # Product recommendations
    if any(k in text for k in ["jan dhan", "jandhan", "suraksha", "jeeivan jyoti", "jee", "recurring deposit", "rd", "post office"]):
        return "product"

    # Cashflow from bank SMS
    if any(k in text for k in ["credited", "debited", "bal", "avail bal", "upi", "rs.", "rupees", "credited to", "debit"]):
        return "cashflow"

    return "cashflow"


@dataclass
class DispatchResult:
    agent: str
    reply: str
    used_language: str
    updates: dict[str, Any]


def dispatch_chat(req: ChatRequest) -> DispatchResult:
    init_db()

    chosen_agent = (req.agent or "auto").strip().lower()
    if chosen_agent == "auto":
        chosen_agent = detect_agent(req.message)

    agent = get_agent(chosen_agent)
    out: AgentOutput = agent.run(message=req.message, language=req.language, user_id=req.user_id)

    # Apply optional translation on the final reply.
    reply = translate_if_needed(out.reply_en, req.language)

    # Save transactional updates (used mainly by cashflow).
    updates = out.updates or {}
    txns = updates.get("transactions") or []
    if txns:
        record_transactions(user_id=req.user_id, transactions=txns)

    # Save chat history.
    save_chat_history(
        user_id=req.user_id,
        agent=chosen_agent,
        user_msg=req.message,
        bot_reply=reply,
    )

    return DispatchResult(
        agent=chosen_agent,
        reply=reply,
        used_language=req.language,
        updates=updates,
    )

