import re
from typing import List, Tuple

from companion_backend.agents.base import AgentOutput, RuleBaseAgent


class ProductAgent(RuleBaseAgent):
    key = "product"

    def _pick(self, text: str) -> List[Tuple[str, str]]:
        t = text.lower()
        recs: List[Tuple[str, str]] = []

        if any(k in t for k in ["insurance", "life", "family", "protection", "death"]):
            if any(k in t for k in ["accident", "safety", "daily life", "bike", "travel"]):
                recs.append(("PM Suraksha Bima", "PM Suraksha Bima - Rs.20/year (accident insurance)"))
            else:
                recs.append(("PM Jeevan Jyoti Bima", "PM Jeevan Jyoti Bima - Rs.330/year (life insurance)"))

        if any(k in t for k in ["zero balance", "no balance", "free", "jan dhan", "jandhan"]):
            recs.append(("Jan Dhan account", "Jan Dhan account - simple account for low fees and access"))

        if any(k in t for k in ["monthly", "monthly saving", "save every month", "rd", "recurring deposit", "sip"]):
            recs.append(("Post Office RD", "Post Office RD - save a fixed monthly amount for safety"))

        if any(k in t for k in ["savings", "safe", "keep money", "post office savings", "pension"]):
            recs.append(("Post Office Savings", "Post Office Savings - easy savings option (safe and simple)"))

        # Fallback: if no match, suggest 2 common options.
        if not recs:
            recs = [
                ("Jan Dhan account", "Jan Dhan account - easy to open, generally low/no fees"),
                ("Post Office RD", "Post Office RD - save monthly in small amounts"),
            ]

        # Deduplicate by name while preserving order.
        seen = set()
        final: List[Tuple[str, str]] = []
        for name, line in recs:
            if name not in seen:
                seen.add(name)
                final.append((name, line))
        return final[:2]

    def run(self, message: str, language: str, user_id: str) -> AgentOutput:
        text = message or ""
        recs = self._pick(text)

        lines = ["🏦 Simple recommendations:"]
        for _, rec_line in recs:
            lines.append(f"- {rec_line}")

        lines.append("Tip: Choose based on your goal (savings vs insurance vs monthly saving).")
        reply = "\n".join(lines)
        return AgentOutput(reply_en=reply, updates={})

