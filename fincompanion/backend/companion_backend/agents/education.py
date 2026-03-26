from companion_backend.agents.base import AgentOutput, RuleBaseAgent
import random

class EducationAgent(RuleBaseAgent):
    key = "education"

    def run_dashboard(self, affordability_status: str, has_risk: bool) -> AgentOutput:
        lessons = {
            "risk": [
                {
                    "title": "Spotting Scams",
                    "content": "A bank will never send you a link via SMS asking for your OTP or PIN. Scammers use fake links to steal your money. If you receive one, delete it instantly.",
                    "title_ta": "மோசடிகளை கண்டறிதல்",
                    "content_ta": "உங்கள் OTP அல்லது PIN ஐக் கேட்கும் லிங்க்கை வங்கி ஒருபோதும் SMS மூலம் அனுப்பாது. மோசடிக்காரர்கள் உங்கள் பணத்தை திருட போலி லிங்க்களை பயன்படுத்துகின்றனர். உங்களுக்கு வந்தால், உடனடியாக அதை அழிக்கவும்."
                }
            ],
            "poor_cashflow": [
                {
                    "title": "Beware of High EMIs & Deadlines",
                    "content": "EMI makes buying things easy, but it locks up your future income. Always check total interest. Missing an EMI deadline leads to heavy penalties and ruins your credit score. Pay 2 days before the deadline!",
                    "title_ta": "EMI மற்றும் காலக்கெடு பற்றிய எச்சரிக்கை",
                    "content_ta": "EMI மூலம் பொருட்களை வாங்குவது எளிது, ஆனால் அது உங்கள் எதிர்கால வருமானத்தை முடக்குகிறது. எப்போதும் மொத்த வட்டிய சரிபார்க்கவும். உங்களின் EMI காலக்கெடுவை தவறவிட்டால் அதிக அபராதம் விதிக்கப்படும். காலக்கெடுவிற்கு 2 நாட்களுக்கு முன்பே செலுத்துங்கள்!"
                }
            ],
            "good_cashflow": [
                {
                    "title": "What is an RD?",
                    "content": "Since you have steady savings, consider an RD (Recurring Deposit) in a Post Office. It locks away your extra money safely and gives you interest on top.",
                    "title_ta": "RD என்றால் என்ன?",
                    "content_ta": "உங்களிடம் நிலையான சேமிப்பு இருப்பதால், போஸ்ட் ஆபிஸில் RD (தொடர் வைப்பு நிதி) பற்றி சிந்தியுங்கள். இது உங்கள் கூடுதல் பணத்தை பாதுகாக்கிறது மற்றும் வட்டியும் வழங்குகிறது."
                }
            ]
        }

        # Select a lesson
        if has_risk:
            lesson = random.choice(lessons["risk"])
        elif affordability_status == "Needs Improvement":
            lesson = random.choice(lessons["poor_cashflow"])
        else:
            lesson = random.choice(lessons["good_cashflow"])

        data = {
            "title": lesson["title"],
            "content": lesson["content"],
            "title_ta": lesson["title_ta"],
            "content_ta": lesson["content_ta"]
        }

        reply = f"Today's Lesson: {lesson['title']} — {lesson['content']}"
        return AgentOutput(reply_en=reply, data=data)
