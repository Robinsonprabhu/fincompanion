from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str
    agent: str = Field(default="auto", description="cashflow|riskguard|product|education|budget|merchant|auto")
    language: str = "Tamil"
    user_id: str = "demo_user"


class ProfileRequest(BaseModel):
    """
    Bank profile used for personalization + remembering preferred agent.
    Stored in MongoDB collection `profiles`.
    """

    user_id: str = "demo_user"
    name: str | None = None
    bank_name: str | None = None
    account_type: str | None = None
    preferred_agent: str = Field(
        default="auto",
        description="cashflow|riskguard|product|education|budget|merchant|auto",
    )


class SMSRequest(BaseModel):
    user_id: str = "demo_user"

