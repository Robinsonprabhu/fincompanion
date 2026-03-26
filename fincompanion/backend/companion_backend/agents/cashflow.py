from companion_backend.agents.base import AgentOutput, RuleBaseAgent
from typing import List, Dict, Any

class CashflowAgent(RuleBaseAgent):
    key = "cashflow"

    def run_dashboard(self, income: float, expense: float) -> AgentOutput:
        savings = income - expense
        
        safe_saving_target = income * 0.20
        safe_borrowing_limit = income * 0.30

        affordability = "Good" if savings >= safe_saving_target else "Needs Improvement"

        data = {
            "income": income,
            "expense": expense,
            "savings": savings,
            "safe_saving_target": safe_saving_target,
            "safe_borrowing_limit": safe_borrowing_limit,
            "affordability_status": affordability,
            "text_en": f"Your weekly income is ₹{income} and expenses are ₹{expense}. You saved ₹{savings}. Your safe saving target is ₹{safe_saving_target:.0f}.",
            "text_ta": f"உங்கள் வாராந்திர வருமானம் ₹{income} மற்றும் செலவுகள் ₹{expense}. நீங்கள் சேமித்தது ₹{savings}. உங்களின் பாதுகாப்பான சேமிப்பு இலக்கு ₹{safe_saving_target:.0f}."
        }

        reply = data["text_en"]
        return AgentOutput(reply_en=reply, data=data)
