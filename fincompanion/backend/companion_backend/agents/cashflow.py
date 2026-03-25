import re
from typing import List

from companion_backend.agents.base import AgentOutput, RuleBaseAgent


# Capture full rupee amounts like 5000, 12,340, 250.50 (with or without commas).
_RUPEE_RE = re.compile(r"(?:rs\.?|inr|₹)?\s*([0-9][0-9,]*(?:\.[0-9]+)?)")


def _parse_amount(s: str) -> float:
    s = s.replace(",", "").strip()
    try:
        return float(s)
    except ValueError:
        return 0.0


def _extract_amount_after(text: str, keyword: str, max_chars: int = 60) -> float:
    # Example: "HDFC: Rs.5000 credited ..." or "debited Rs.800 ..."
    pattern = re.compile(
        rf"(?i)\b{re.escape(keyword)}\b.{0,{max_chars}}(?:rs\.?|₹)?\s*{_RUPEE_RE.pattern}"
    )
    m = pattern.search(text)
    if not m:
        return 0.0
    return _parse_amount(m.group(1))


def _extract_amount_before(text: str, keyword: str, max_chars: int = 60) -> float:
    # Example: "Rs.5000 was credited ..." (amount before keyword)
    pattern = re.compile(
        rf"(?i)(?:rs\.?|₹)?\s*{_RUPEE_RE.pattern}.{{0,{max_chars}}}\b{re.escape(keyword)}\b"
    )
    m = pattern.search(text)
    if not m:
        return 0.0
    return _parse_amount(m.group(1))


def _extract_credit_amount(text: str) -> float:
    # Try common patterns: "credited" or "credit"
    for kw in ["credited", "credit"]:
        amt = _extract_amount_after(text, kw)
        if amt > 0:
            return amt
        amt = _extract_amount_before(text, kw)
        if amt > 0:
            return amt
    return 0.0


def _extract_debit_amount(text: str) -> float:
    for kw in ["debited", "debit", "paid", "payment"]:
        amt = _extract_amount_after(text, kw)
        if amt > 0:
            return amt
        amt = _extract_amount_before(text, kw)
        if amt > 0:
            return amt
    return 0.0


def _extract_balance(text: str) -> float:
    balance_re = re.compile(r"(?i)(?:bal|avail bal)\s*[:\-]?\s*(?:rs\.?|₹)?\s*([0-9][0-9,]*)")
    m = balance_re.search(text)
    if not m:
        return 0.0
    return _parse_amount(m.group(1))


class CashflowAgent(RuleBaseAgent):
    key = "cashflow"

    def run(self, message: str, language: str, user_id: str) -> AgentOutput:
        text = message or ""
        credit = _extract_credit_amount(text)
        debit = _extract_debit_amount(text)
        balance = _extract_balance(text)

        # If we failed to detect credit/debit amounts, fall back to extracting any rupee amount.
        if credit == 0 and debit == 0:
            nums: List[float] = [_parse_amount(m.group(1)) for m in _RUPEE_RE.finditer(text)]
            if nums:
                # Heuristic: if "debit" words exist, treat first number as debit, else credit.
                lower = text.lower()
                if any(k in lower for k in ["debit", "debited", "paid", "bill", "recharge", "electricity"]):
                    debit = nums[0]
                else:
                    credit = nums[0]

        net = credit - debit

        reply_lines: List[str] = []
        if credit > 0:
            reply_lines.append(f"✅ Income: ₹{int(credit)}")
        if debit > 0:
            reply_lines.append(f"✅ Expense: ₹{int(debit)}")

        if not reply_lines:
            reply = (
                "📊 I can help read your bank SMS.\n"
                "Please paste the SMS that shows `credited/debited` and `Bal:`."
            )
            return AgentOutput(reply_en=reply, updates={})

        reply_lines.append(f"📌 Net change: {'+' if net >= 0 else '-'}₹{int(abs(net))}")

        if balance > 0:
            prev = balance - net
            reply_lines.append(f"💳 Balance: ₹{int(prev)} → ₹{int(balance)}")

        reply_lines.append("Tip: Save at least ₹50–₹100 every week, even small amounts.")
        reply = "\n".join(reply_lines)

        txns = []
        if credit > 0:
            txns.append({"type": "credit", "amount": credit, "description": "Cashflow credit from SMS"})
        if debit > 0:
            txns.append({"type": "debit", "amount": debit, "description": "Cashflow debit from SMS"})

        return AgentOutput(reply_en=reply, updates={"transactions": txns})

