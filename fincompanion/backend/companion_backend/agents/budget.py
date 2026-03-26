import re
from typing import List, Optional

from companion_backend.agents.base import AgentOutput, RuleBaseAgent


_AMT_RE = r"([0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]+)?|[0-9]+)"
_AMT_NUM_RE = re.compile(_AMT_RE)


def _to_float(s: str) -> float:
    return float(s.replace(",", "").strip())


def _extract_amount_after_keywords(text: str, keywords: List[str], window: int = 28) -> float:
    total = 0.0
    for kw in keywords:
        # kw ... ₹123
        pat = re.compile(rf"(?i)\b{re.escape(kw)}\b.{{0,{window}}}(?:rs\.?|inr|₹)?\s*{_AMT_NUM_RE.pattern}")
        for m in pat.finditer(text):
            try:
                total += _to_float(m.group(1))
            except Exception:
                pass
    return total


class BudgetAgent(RuleBaseAgent):
    key = "budget"

    def run(self, message: str, language: str, user_id: str, profile: dict | None = None) -> AgentOutput:
        text = (message or "").lower()

        income = _extract_amount_after_keywords(text, ["income", "salary", "earnings", "earn"], window=30)
        expense = _extract_amount_after_keywords(
            text,
            ["expense", "expenses", "spend", "spent", "rent", "bill", "bills", "cost", "emI", "emi"],
            window=30,
        )

        # If user just typed two amounts without keywords, try a simple heuristic.
        if income == 0 and expense == 0:
            nums = [float(x.replace(",", "")) for x in _AMT_NUM_RE.findall(message or "")]
            if len(nums) >= 2:
                income = nums[0]
                expense = nums[1]

        if income <= 0 and expense <= 0:
            reply = (
                "📅 Simple budget plan.\n"
                "Tell me your income and your main expenses.\n"
                "Example: Income ₹3000, Expenses ₹2000."
            )
            return AgentOutput(reply_en=reply, updates={})

        if income <= 0:
            reply = (
                f"📅 I found your expenses as about ₹{int(expense)}.\n"
                "Now tell me your income (monthly). Example: Income ₹3000."
            )
            return AgentOutput(reply_en=reply, updates={})

        if expense <= 0:
            reply = (
                f"📅 I found your income as about ₹{int(income)}.\n"
                "Now tell me your main expenses (monthly). Example: Expenses ₹2000."
            )
            return AgentOutput(reply_en=reply, updates={})

        savings_now = income - expense
        needs = 0.5 * income
        wants = 0.3 * income
        savings_goal = 0.2 * income

        status = "On Track" if savings_now >= savings_goal else "Need improvement"
        short_tip = (
            "If savings are low, cut wants (small daily spending) and pay yourself first."
            if status != "On Track"
            else "Keep doing this. Even small extra savings helps."
        )

        reply = (
            "📅 Your Budget Plan (50-30-20)\n"
            f"Income: ₹{int(income)}\n"
            f"Needs (50%): ₹{int(needs)}\n"
            f"Wants (30%): ₹{int(wants)}\n"
            f"Savings goal (20%): ₹{int(savings_goal)}\n"
            f"Your current savings (income-expense): ₹{int(savings_now)}\n"
            f"Status: {status}\n"
            f"Tip: {short_tip}"
        )
        return AgentOutput(reply_en=reply, updates={})

