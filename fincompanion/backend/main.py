from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os

from companion_backend.agent_system import dispatch_chat
from companion_backend.agents.registry import get_agent
from companion_backend.db import compute_dashboard, fetch_recent_history, init_db
from companion_backend.profile_db import fetch_profile, init_profile_db, upsert_profile
from companion_backend.schemas import ChatRequest, ProfileRequest, SMSRequest


# ─── App Setup ───────────────────────────────────────────────────────────────
app = FastAPI(title="Financial Companion API (Rule-Based Agents)")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# Keep the same demo SMS list (used by both UI and API).
FAKE_SMS = [
    "HDFC Bank: Rs.5000 credited to your account on 24-Mar. Bal: Rs.12,340",
    "SBI: Rs.800 debited for electricity bill. Avail bal: Rs.11,540",
    "Paytm: Rs.250 debited. UPI ref: 123456. Bal: Rs.11,290",
    "HDFC: Rs.1500 credited. Salary from employer. Bal: Rs.12,790",
    "WARNING: Click here to claim Rs.50,000 prize: bit.ly/win99 - Act now!",
    "SBI: Rs.300 debited. Mobile recharge. Bal: Rs.12,490",
    "Alert: Your KYC will expire! Share OTP 4521 to avoid account block.",
    "HDFC: Rs.200 debited. Water bill paid. Bal: Rs.12,290",
]


@app.on_event("startup")
def _startup() -> None:
    init_db()
    init_profile_db()


@app.get("/")
def root():
    groq_model = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
    return {
        "status": "Financial Companion API running",
        "model": f"rule-based + optional translation ({groq_model})",
        "cost": "FREE",
    }


@app.post("/chat")
def chat(req: ChatRequest):
    result = dispatch_chat(req)
    return {"reply": result.reply, "agent": result.agent, "language": req.language}


@app.post("/profile")
def save_profile(req: ProfileRequest):
    upsert_profile(
        user_id=req.user_id,
        name=req.name,
        bank_name=req.bank_name,
        account_type=req.account_type,
        preferred_agent=req.preferred_agent,
    )
    return {"status": "ok", "profile": fetch_profile(req.user_id)}


@app.get("/profile/{user_id}")
def get_profile(user_id: str):
    return {"profile": fetch_profile(user_id)}


@app.get("/sms/feed")
def get_sms_feed():
    """Returns simulated SMS messages for demo"""
    return {"sms_list": FAKE_SMS}


@app.post("/sms/analyze")
def analyze_all_sms(req: SMSRequest):
    """Run risk guard rules on all demo SMS messages"""
    risk_agent = get_agent("riskguard")
    results = []
    for sms in FAKE_SMS:
        out = risk_agent.run(message=sms, language="English", user_id=req.user_id)
        first_line = (out.reply_en or "").strip().splitlines()[0].upper()
        verdict = "DANGER" if "DANGER" in first_line else "SAFE"
        results.append({"sms": sms, "verdict": verdict})
    return {"results": results}


@app.get("/history/{user_id}")
def get_history(user_id: str):
    return {"history": fetch_recent_history(user_id=user_id, limit=20)}


@app.get("/dashboard/{user_id}")
def get_dashboard(user_id: str):
    return compute_dashboard(user_id)
