# FinSathi — Financial Companion App
## 100% FREE Tech Stack | No Credit Card | No Paid APIs

---

## STEP 1 — Get Your FREE Groq API Key (5 minutes)
1. Go to: https://groq.com
2. Click "Sign Up Free"
3. Go to "API Keys" tab
4. Click "Create API Key"
5. Copy the key (starts with gsk_...)

---

## STEP 2 — Install Python Requirements

```bash
cd backend
pip install fastapi uvicorn groq pydantic
```

---

## STEP 3 — Add Your API Key

Open `backend/main.py` and replace:
```
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "YOUR_FREE_GROQ_KEY_HERE")
```
With:
```
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "gsk_your_actual_key_here")
```

OR set environment variable (better):
```bash
# Mac/Linux:
export GROQ_API_KEY=gsk_your_key_here

# Windows:
set GROQ_API_KEY=gsk_your_key_here
```

---

## STEP 4 — Run the Backend

```bash
cd backend
uvicorn main:app --reload
```
You will see: "Uvicorn running on http://127.0.0.1:8000"

---

## STEP 5 — Open the Frontend

Just double-click: `frontend/index.html`
(Opens in your browser. That's it!)

---

## FREE TECH STACK USED

| Component    | Tool            | Cost  |
|-------------|-----------------|-------|
| AI / LLM    | Groq + LLaMA 3.1| FREE  |
| Backend     | FastAPI Python  | FREE  |
| Database    | SQLite          | FREE  |
| Frontend    | HTML + CSS + JS | FREE  |
| Fonts       | Google Fonts    | FREE  |
| Deployment  | Localhost/ngrok | FREE  |

---

## 6 AGENTS INCLUDED

1. **Cash Flow Agent** — Reads SMS, tracks income & expenses
2. **Risk Guard Agent** — Detects scams, fraud, suspicious links
3. **Bank Match Agent** — Recommends right savings products
4. **Education Agent** — Teaches finance in local language
5. **Budget Planner** — Plans weekly/monthly budget
6. **Merchant Checker** — Checks transaction patterns

---

## LANGUAGES SUPPORTED
- Tamil, Hindi, Telugu, Kannada, English

---

## DEMO STORY (use this for judges)
"Ravi is a chai stall owner. He gets a suspicious SMS about a ₹50,000 prize.
He pastes it into FinSathi → Risk Guard instantly warns him in Tamil: DANGER!
Then Cash Flow Agent shows he saved ₹2,200 this week.
Bank Match Agent suggests PM Suraksha Bima insurance for just ₹20/year.
Education Agent explains what insurance means in 3 simple sentences."

---

## API ENDPOINTS
- GET  /          → Health check
- POST /chat      → Send message to any agent
- GET  /sms/feed  → Get demo SMS messages
- GET  /dashboard/{user_id} → Get summary stats
- GET  /history/{user_id}   → Chat history

---

## IF GROQ DOESN'T WORK — Backup Options
1. Google Gemini: https://aistudio.google.com (free, no card)
2. Together.ai: https://together.ai ($5 free credits)
3. Ollama (offline): https://ollama.com → run `ollama run llama3.1`
