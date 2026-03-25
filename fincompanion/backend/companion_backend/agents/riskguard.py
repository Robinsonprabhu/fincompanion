import re
from typing import List

from companion_backend.agents.base import AgentOutput, RuleBaseAgent


def _contains_any(text: str, markers: List[str]) -> bool:
    t = text.lower()
    return any(m in t for m in markers)


class RiskGuardAgent(RuleBaseAgent):
    key = "riskguard"

    DANGER_PREFIX = "🚨 DANGER:"
    SAFE_PREFIX = "✅ SAFE:"

    def run(self, message: str, language: str, user_id: str) -> AgentOutput:
        text = message or ""
        lower = text.lower()

        scam_markers = [
            "bit.ly",
            "tinyurl",
            "t.co",
            "claim",
            "prize",
            "winner",
            "free gift",
            "act now",
            "urgent",
            "kyc",
            "otp",
            "one time password",
            "share otp",
            "account block",
            "avoid account block",
            "password",
            "atm pin",
            "pin",
            "click here",
            "verify your account",
            "install app",
            "update your account",
        ]

        has_link = any(x in lower for x in ["http://", "https://", "bit.ly", "tinyurl"])
        has_scam_words = _contains_any(lower, scam_markers)
        asks_for_otp = "otp" in lower and any(x in lower for x in ["share", "send", "give", "write", "enter"])
        asks_for_pin = any(x in lower for x in ["pin", "atm pin", "password", "cvv"])

        is_danger = bool(has_link or has_scam_words or asks_for_otp or asks_for_pin)

        bank_update = any(k in lower for k in ["credited", "debit", "debited", "bal", "avail bal", "upi ref"])
        if not is_danger and not bank_update:
            # Unclear messages are safer to treat as suspicious.
            is_danger = True

        if is_danger:
            # Two sentences reason (simple and direct).
            reason = "This message asks you to click a link or share OTP/PIN, which scammers use to steal money."
            next_step = "Do not click or reply; delete it and verify using your bank app or official customer care."
            reply = f"{self.DANGER_PREFIX}\n{reason}\n{next_step}"
        else:
            reason = "This looks like a normal bank SMS with credited/debited details."
            next_step = "Keep it for your record. If something feels wrong, confirm in your bank app."
            reply = f"{self.SAFE_PREFIX}\n{reason}\n{next_step}"

        return AgentOutput(reply_en=reply, updates={})

