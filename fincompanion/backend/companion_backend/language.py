import os
from typing import Optional
from dotenv import load_dotenv

# Load variables from .env if present
load_dotenv()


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
            marker = "✅ SAFE"
        elif reply_en.startswith("🚨 DANGER"):
            marker = "🚨 DANGER"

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

