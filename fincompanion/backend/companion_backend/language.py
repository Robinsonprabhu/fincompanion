import os
from typing import Any, Optional
from pathlib import Path
from dotenv import load_dotenv

# Load variables from `backend/.env` reliably (independent of where uvicorn is started from).
_ENV_PATH = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(dotenv_path=str(_ENV_PATH))


def normalize_language(language: str) -> str:
    lang = (language or "").strip().lower()
    if lang in {"tamil", "ta"}:
        return "Tamil"
    if lang in {"hindi", "hi"}:
        return "Hindi"
    if lang in {"telugu", "te"}:
        return "Telugu"
    if lang in {"kannada", "kn"}:
        return "Kannada"
    return "English"


def _groq_api_key() -> str:
    # Key is now loaded from .env automatically
    return os.getenv("GROQ_API_KEY", "").strip()


def translate_to_english(text: str, source_language: str) -> str:
    """
    Translates the incoming user message to English if it's not English.
    This allows rule-based agents (which use English keywords) to work smoothly.
    """
    source_language = normalize_language(source_language)
    if source_language == "English" or not text.strip():
        return text

    key = _groq_api_key()
    if not key:
        return text

    try:
        from groq import Groq

        client = Groq(api_key=key)
        model = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

        system = f"You are a translation assistant. Translate the following user message from {source_language} into simple English. Return ONLY the English translation, without any explanations or extra text."
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": text},
            ],
            max_tokens=220,
            temperature=0.2,
        )
        return resp.choices[0].message.content.strip()
    except Exception:
        # Fallback to original text if translation fails
        return text


def translate_if_needed(reply_en: str, language: str) -> str:
    """
    Best-effort translation.
    - If GROQ_API_KEY is missing, returns English.
    - Tries to keep the leading SAFE/DANGER marker unchanged (if present).
    """
    language = normalize_language(language)
    if language == "English":
        return reply_en

    key = _groq_api_key()
    if not key:
        return reply_en

    try:
        from groq import Groq

        client = Groq(api_key=key)
        model = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

        marker = ""
        if reply_en.startswith("✅ SAFE"):
            marker = "✅ SAFE:" if reply_en.startswith("✅ SAFE:") else "✅ SAFE"
        elif reply_en.startswith("🚨 DANGER"):
            marker = "🚨 DANGER:" if reply_en.startswith("🚨 DANGER:") else "🚨 DANGER"

        system = f"""You are a translation assistant.
Translate the following reply into {language} for first-time banking users.
Rules:
1) Keep numbers (₹, amounts) exactly as they appear.
2) If there is a leading marker like "{marker}" then keep it exactly at the start.
3) Keep meaning, be simple, and short.
"""
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": reply_en},
            ],
            max_tokens=220,
            temperature=0.2,
        )
        return resp.choices[0].message.content.strip()
    except Exception:
        return reply_en


def enhance_and_translate_if_needed(
    reply_en: str,
    user_message: str,
    agent_key: str,
    language: str,
    recent_history: Optional[list[dict[str, Any]]] = None,
    profile: Optional[dict[str, Any]] = None,
) -> str:
    """
    If GROQ is configured:
    - Enhances the rule-based reply (more actionable fintech logic)
    - Localizes it into the requested language
    - Keeps SAFE/DANGER marker exactly at the start (if present)

    If GROQ is missing:
    - Falls back to existing `translate_if_needed` behavior.
    """
    target_language = normalize_language(language)
    key = _groq_api_key()
    if not key:
        return translate_if_needed(reply_en, language)

    try:
        from groq import Groq

        client = Groq(api_key=key)
        model = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

        marker = ""
        if reply_en.startswith("✅ SAFE"):
            marker = "✅ SAFE:" if reply_en.startswith("✅ SAFE:") else "✅ SAFE"
        elif reply_en.startswith("🚨 DANGER"):
            marker = "🚨 DANGER:" if reply_en.startswith("🚨 DANGER:") else "🚨 DANGER"

        bank_name = ""
        account_type = ""
        preferred_agent = ""
        try:
            bank_details = (profile or {}).get("bank_details") if isinstance(profile, dict) else None
            prefs = (profile or {}).get("preferences") if isinstance(profile, dict) else None
            bank_name = (bank_details or {}).get("bank_name") or ""
            account_type = (bank_details or {}).get("account_type") or ""
            preferred_agent = (prefs or {}).get("preferred_agent") or ""
        except Exception:
            pass

        profile_summary = (
            f"Bank: {bank_name or 'Not set'}; Account type: {account_type or 'Not set'}; "
            f"Preferred agent: {preferred_agent or 'Not set'}"
        )

        history_txt = ""
        try:
            if recent_history:
                # Keep prompt small: last few user/bot pairs in chronological order.
                trimmed = recent_history[-6:]
                lines = []
                for item in trimmed:
                    user = item.get("user") if isinstance(item, dict) else None
                    bot = item.get("bot") if isinstance(item, dict) else None
                    if user:
                        lines.append(f"User: {user}")
                    if bot:
                        lines.append(f"Assistant: {bot}")
                history_txt = "\n".join(lines)
        except Exception:
            history_txt = ""

        system = f"""You are FinSathi, a personal financial assistant for everyday users.
Your job: answer the user's question correctly in {target_language}, using the profile and conversation context.

Inputs:
1) User message: {user_message}
2) Agent: {agent_key}
3) Rule-based draft reply (may be incomplete): {reply_en}
4) Saved profile summary: {profile_summary}
5) Recent conversation (may help context): {history_txt or "None"}

Output rules (important):
1) Return ONLY the final reply text (no headings like "Answer:").
2) Language: respond in {target_language}.
3) Keep all rupee amounts and numbers exactly as they appear in the draft when they are present.
   - If the draft doesn't contain numbers, it's fine to use only numbers required for correctness.
4) If the draft starts with a security marker, keep it exactly at the very start:
   - Marker prefix: "{marker}" (do not translate or alter it).
5) Never ask for or repeat OTP/PIN/account numbers; do not give instructions that collect sensitive secrets.
6) Use the profile summary to personalize tips (but do not expose private details).
7) Be human-like: friendly, clear, and conversational. Keep it helpful and not overly technical.
8) If you are missing key details, ask 1-2 clarifying questions.
9) You may ignore the draft if it conflicts with the correct answer; the goal is correctness.
"""

        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "system", "content": system}],
            max_tokens=360,
            temperature=0.25,
        )
        return resp.choices[0].message.content.strip()
    except Exception:
        # If Groq enhancement fails, keep the app stable.
        return translate_if_needed(reply_en, language)

