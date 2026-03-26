from companion_backend.agents.base import RuleBaseAgent
from companion_backend.agents.budget import BudgetAgent
from companion_backend.agents.cashflow import CashflowAgent
from companion_backend.agents.education import EducationAgent
from companion_backend.agents.merchant import MerchantAgent
from companion_backend.agents.product import ProductAgent
from companion_backend.agents.riskguard import RiskGuardAgent
from companion_backend.agents.general import GeneralFintechAgent


AGENTS: dict[str, RuleBaseAgent] = {
    "cashflow": CashflowAgent(),
    "riskguard": RiskGuardAgent(),
    "product": ProductAgent(),
    "education": EducationAgent(),
    "budget": BudgetAgent(),
    "merchant": MerchantAgent(),
    "general": GeneralFintechAgent(),
}


def get_agent(key: str) -> RuleBaseAgent:
    k = (key or "").strip().lower()
    if k in AGENTS:
        return AGENTS[k]
    # Safe default: general
    return AGENTS["general"]

