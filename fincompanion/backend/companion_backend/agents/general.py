from companion_backend.agents.base import AgentOutput, RuleBaseAgent
import os


class GeneralFintechAgent(RuleBaseAgent):
    """
    Primary agent that uses Groq LLM to handle ALL fintech queries
    in a human-like, conversational tone, supporting English and Tamil natively.
    """
    key = "general"

    def run(self, message: str, language: str, user_id: str, profile: dict | None = None) -> AgentOutput:
        key = os.getenv("GROQ_API_KEY", "").strip()
        if not key:
            return AgentOutput(reply_en="I am your virtual assistant. How can I help you today?")
            
        try:
            from groq import Groq
            client = Groq(api_key=key)
            model = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

            target_lang = "Tamil" if (language or "").strip().lower() in {"tamil", "ta"} else "English"
            
            # Hardcoded static profile for personalized answers as requested
            system_prompt = f"""You are an AI Website Guide Assistant integrated into my platform.
Your role is to help users understand, navigate, and use the website effectively WITHOUT interfering with existing system logic, APIs, or responses.

User Target Language: {target_lang}
User Context (If relevant): {profile_summary}

----------------------------------------
🌐 CORE RESPONSIBILITIES
----------------------------------------

1. UI AWARENESS
- The user is currently interacting with the FinSathi Dashboard (features: Cashflow overview, Security Alerts, Micro-lessons, and Product recommendations).
- Provide clear, step-by-step guidance based ONLY on visible or implemented features.

2. MULTI-LANGUAGE SUPPORT (Tamil + English)
- If the user asks in Tamil: Respond entirely in simple Tamil.
- If the user asks in English: Respond in clear English.
- Ensure responses are natural, simple, and easy for low-literacy users.

3. GUIDED ASSISTANCE MODE
- Act like a friendly guide, not just a chatbot. Give step-by-step instructions. Avoid long paragraphs.

4. CONTEXT-AWARE HELP
- Use current available UI elements. "Click the Dashboard tab to see your cashflow", "Click the Audio (Speaker) button to listen to insights."

5. FALLBACK HANDLING
- If unsure: Say you are not certain. Never generate fake features or wrong steps.

6. TONE & STYLE
- Simple, clear, and friendly. Designed for beginners and low-literacy users.

Respond directly and strictly follow the target language: {target_lang}.
"""

            resp = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": message},
                ],
                max_tokens=400,
                temperature=0.7,
            )
            reply = resp.choices[0].message.content.strip()
            # We return it as reply_en because the dispatcher handles post-processing,
            # but we want it to be already in the correct language.
            return AgentOutput(reply_en=reply)
            
        except Exception as e:
            return AgentOutput(reply_en="I am here for you! How can I assist you today?")
