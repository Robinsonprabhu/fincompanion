from companion_backend.agents.base import AgentOutput, RuleBaseAgent
from typing import List, Dict, Any

class ProductAgent(RuleBaseAgent):
    key = "product"

    def run_dashboard(self, safe_saving_target: float) -> AgentOutput:
        products = [
            {"name": "PM Suraksha Bima", "desc": "Accident insurance for ₹20/year", "name_ta": "PM சுரக்ஷா பீமா", "desc_ta": "ஆண்டுக்கு ₹20 விபத்து காப்பீடு", "cost": 20, "type": "insurance"},
            {"name": "PM Jeevan Jyoti Bima", "desc": "Life insurance for ₹330/year", "name_ta": "PM ஜீவன் ஜோதி பீமா", "desc_ta": "ஆண்டுக்கு ₹330 ஆயுள் காப்பீடு", "cost": 330, "type": "insurance"},
            {"name": "Jan Dhan Account", "desc": "Zero balance account, free", "name_ta": "ஜன் தன் கணக்கு", "desc_ta": "ஜீரோ பேலன்ஸ் கணக்கு, இலவசம்", "cost": 0, "type": "banking"},
            {"name": "Post Office RD", "desc": "Save ₹100/month safely", "name_ta": "போஸ்ட் ஆபிஸ் RD", "desc_ta": "மாதம் ₹100 பாதுகாப்பாக சேமிக்கவும்", "cost": 100, "type": "savings"},
            {"name": "Fixed Deposit", "desc": "Save ₹500/month for high interest", "name_ta": "நிலை வைப்பு (Fixed Deposit)", "desc_ta": "அதிக வட்டிக்கு மாதம் ₹500 சேமிக்கவும்", "cost": 500, "type": "savings"},
        ]

        monthly_capacity = safe_saving_target * 4
        
        suitable = []
        for p in products:
            if p["cost"] <= monthly_capacity or p["cost"] == 0:
                suitable.append(p)

        shortlist = suitable[:2] if suitable else [products[2], products[3]]

        text_en = "Based on your income, recommended products are: " + ". ".join([p["name"] for p in shortlist])
        text_ta = "உங்கள் வருமானத்தின் அடிப்படையில், பரிந்துரைக்கப்படும் திட்டங்கள்: " + ", ".join([p["name_ta"] for p in shortlist])

        data = {
            "shortlist": shortlist,
            "text_en": text_en,
            "text_ta": text_ta
        }

        reply = text_en
        return AgentOutput(reply_en=reply, data=data)
