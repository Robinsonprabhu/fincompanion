from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from companion_backend.db import fetch_recent_history, init_db, record_transactions, save_chat_history
from companion_backend.language import enhance_and_translate_if_needed, translate_to_english
from companion_backend.schemas import ChatRequest
from companion_backend.profile_db import fetch_profile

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

    # EMI / loans / insurance education (Tamil added)
    if any(k in text for k in ["emi", "loan", "interest", "rd", "fd", "insurance", "என்றால் என்ன", "கடன்", "வட்டி", "இன்சூரன்ஸ்", "காப்பீடு"]):
        return "education"

    # Budgeting (Tamil added)
    if any(k in text for k in ["budget", "income", "expense", "save", "saving", "needs", "wants", "50-30-20", "பட்ஜெட்", "வருமானம்", "செலவு", "சேமிப்பு"]):
        return "budget"

    # Merchant check (Tamil added)
    if any(k in text for k in ["merchant", "buyer", "seller", "customer", "shop", "vendor", "supplier", "வியாபாரி", "கடை", "விற்பனையாளர்", "வாங்குபவர்"]):
        return "merchant"

    # Product recommendations (Tamil added)
    if any(k in text for k in ["jan dhan", "jandhan", "suraksha", "jeeivan jyoti", "jee", "recurring deposit", "rd", "post office", "திட்டம்", "வங்கி கணக்கு", "தபால் நிலையம்"]):
        return "product"

    # Cashflow from bank SMS (Tamil added)
    if any(k in text for k in ["credited", "debited", "bal", "avail bal", "upi", "rs.", "rupees", "credited to", "debit", "வரவு", "பற்று", "கணக்கில்", "இருப்பு"]):
        return "cashflow"

    return "general"


@dataclass
class DispatchResult:
    agent: str
    reply: str
    used_language: str
    updates: dict[str, Any]


def dispatch_chat(req: ChatRequest) -> DispatchResult:
    init_db()

    # The user wants "full access to Groq" and "answer whatever question".
    # We now bypass rule-based agent detection and use the powerful General LLM agent for everything.
    chosen_agent = "general"
    
    profile = fetch_profile(req.user_id) if req.user_id else None
    history = fetch_recent_history(user_id=req.user_id, limit=6) if req.user_id else None

    agent = get_agent(chosen_agent)
    # We pass the original message (English or Tamil) directly to the LLM agent.
    out: AgentOutput = agent.run(
        message=req.message,
        language=req.language,
        user_id=req.user_id,
        profile=profile,
    )

    # One pass: improve + translate (when Groq is configured).
    # Since 'general' agent already handles localization, this might be redundant, 
    # but we keep it for consistency with other potential non-general agents 
    # and to ensure the formatting (security markers) is perfect.
    reply = enhance_and_translate_if_needed(
        reply_en=out.reply_en,
        user_message=req.message,
        agent_key=chosen_agent,
        language=req.language,
        recent_history=history,
        profile=profile,
    )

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

