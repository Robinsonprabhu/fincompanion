import re

from companion_backend.agents.base import AgentOutput, RuleBaseAgent


class EducationAgent(RuleBaseAgent):
    key = "education"

    def run(self, message: str, language: str, user_id: str) -> AgentOutput:
        text = (message or "").lower()

        if "emi" in text:
            reply = (
                "EMI means you pay a loan in fixed monthly parts. "
                "The bank decides your EMI amount and number of months based on the loan and interest. "
                "Tip: Always check the total interest before you take EMI."
            )
        elif "recurring deposit" in text or re.search(r"\brd\b", text) or "rd" in text:
            reply = (
                "RD means you save a fixed amount every month. "
                "You earn interest on the saved amount and you get maturity money at the end. "
                "Tip: Start with a monthly amount you can pay regularly."
            )
        elif "fixed deposit" in text or re.search(r"\bfd\b", text) or "fd" in text:
            reply = (
                "FD means you keep money locked for a fixed time to earn interest. "
                "The interest rate is decided upfront and your money comes back at maturity. "
                "Tip: Choose a tenure that matches when you need the money."
            )
        elif "insurance" in text or "bima" in text or "cover" in text:
            reply = (
                "Insurance protects your family from big financial losses. "
                "You pay a small premium and if the risk is covered, money is given to you or your family. "
                "Tip: Read what is covered and what is not before buying insurance."
            )
        elif "kyc" in text or "expiry" in text:
            reply = (
                "KYC means your identity details are verified and kept updated at the bank. "
                "If KYC expires, some bank services may stop or become limited. "
                "Tip: Submit documents only through official bank channels."
            )
        elif "loan" in text or "interest" in text:
            reply = (
                "Interest is the extra amount you pay for borrowing money. "
                "Higher interest means you pay more over time even with the same loan amount. "
                "Tip: Compare interest rates before you take a loan."
            )
        else:
            reply = (
                "Financial literacy means understanding how money comes in and goes out. "
                "Simple planning helps you avoid debt and save safely. "
                "Tip: Start a small weekly savings habit today."
            )

        return AgentOutput(reply_en=reply, updates={})

