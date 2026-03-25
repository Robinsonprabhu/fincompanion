from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str
    agent: str = Field(default="auto", description="cashflow|riskguard|product|education|budget|merchant|auto")
    language: str = "Tamil"
    user_id: str = "demo_user"


class SMSRequest(BaseModel):
    user_id: str = "demo_user"

