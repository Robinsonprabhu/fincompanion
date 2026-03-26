from typing import List

from companion_backend.agents.base import AgentOutput, RuleBaseAgent


class MerchantAgent(RuleBaseAgent):
    key = "merchant"

    def run(self, message: str, language: str, user_id: str, profile: dict | None = None) -> AgentOutput:
        text = (message or "").lower()

        red_flags: List[str] = [
            "advance payment",
            "pay first",
            "send money first",
            "only today",
            "urgent",
            "too good to be true",
            "guaranteed profit",
            "no receipt",
            "no refund",
            "transfer to",
            "bank account",
            "upi id",
            "otp",
            "k y c",
        ]

        suspicious = any(flag in text for flag in red_flags) or ("bit.ly" in text)
        if suspicious:
            reply = (
                "🏪 Buyer/Seller check: there are suspicious signals in the message. "
                "Do not pay advance or share OTP; ask for clear product details and use safe payment with receipt."
            )
        else:
            reply = (
                "🏪 Buyer/Seller check: this looks mostly normal. "
                "Still, confirm the item/service, use a safe payment method, and keep the payment receipt."
            )

        return AgentOutput(reply_en=reply, updates={})

