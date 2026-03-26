import re
from typing import List, Dict, Any
from companion_backend.agents.base import AgentOutput, RuleBaseAgent

class RiskGuardAgent(RuleBaseAgent):
    key = "riskguard"

    def run_dashboard(self, recent_texts: List[str]) -> AgentOutput:
        scam_markers = [
            "bit.ly", "tinyurl", "t.co", "claim", "prize", "winner",
            "free gift", "act now", "urgent", "kyc", "otp", "share otp",
            "account block", "password", "atm pin", "click here", "install app"
        ]

        warnings = []
        for text in recent_texts:
            lower = text.lower()
            has_link = any(x in lower for x in ["http://", "https://", "bit.ly", "tinyurl", ".com/", ".in/"])
            has_scam_words = any(m in lower for m in scam_markers)
            asks_for_otp_pin = any(x in lower for x in ["otp", "pin", "password", "cvv"])

            is_danger = bool(has_link or has_scam_words or asks_for_otp_pin)
            if is_danger:
                warnings.append({
                    "text": text,
                    "reason": "Contains suspicious links or asks for sensitive info (OTP/PIN).",
                    "reason_ta": "இதில் சந்தேகத்திற்கிடமான லிங்க் உள்ளது அல்லது ரகசிய தகவல் (OTP/PIN) கேட்கப்படுகிறது."
                })

        if warnings:
            status = "DANGER"
            text_en = f"Warning! We detected {len(warnings)} suspicious message(s)! Do NOT click any links, and do NOT share your OTP. Check with your bank directly."
            text_ta = f"எச்சரிக்கை! {len(warnings)} சந்தேகத்திற்கிடமான செய்திகள் கண்டறியப்பட்டுள்ளன! எந்த லிங்க்கையும் கிளிக் செய்ய வேண்டாம், மற்றும் உங்கள் ஒடிபிய ஷேர் செய்ய வேண்டாம். நேரடியாக வங்கியை அணுகவும்."
        else:
            status = "SAFE"
            text_en = "Your account is safe. No suspicious messages detected."
            text_ta = "உங்கள் கணக்கு பாதுகாப்பாக உள்ளது. சந்தேகத்திற்கிடமான எந்த செய்திகளும் கண்டறியப்படவில்லை."

        data = {
            "status": status,
            "alert_count": len(warnings),
            "warnings": warnings,
            "text_en": text_en,
            "text_ta": text_ta
        }

        return AgentOutput(reply_en=text_en, data=data)
