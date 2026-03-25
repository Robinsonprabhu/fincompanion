import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Iterable, Optional


def get_backend_dir() -> Path:
    # companion_backend/db.py -> companion_backend -> backend
    return Path(__file__).resolve().parents[2]


def get_db_path() -> Path:
    return Path(get_backend_dir() / "fincompanion.db")


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(str(get_db_path()))
    return conn


def init_db() -> None:
    conn = get_conn()
    c = conn.cursor()

    c.execute(
        """
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            agent TEXT,
            user_msg TEXT,
            bot_reply TEXT,
            timestamp TEXT
        )
        """
    )

    c.execute(
        """
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            type TEXT,
            amount REAL,
            description TEXT,
            timestamp TEXT
        )
        """
    )

    conn.commit()
    conn.close()


def save_chat_history(
    user_id: str,
    agent: str,
    user_msg: str,
    bot_reply: str,
    timestamp: Optional[str] = None,
) -> None:
    if timestamp is None:
        timestamp = datetime.utcnow().isoformat()

    conn = get_conn()
    conn.execute(
        """
        INSERT INTO chat_history (user_id, agent, user_msg, bot_reply, timestamp)
        VALUES (?,?,?,?,?)
        """,
        (user_id, agent, user_msg, bot_reply, timestamp),
    )
    conn.commit()
    conn.close()


def fetch_recent_history(user_id: str, limit: int = 20) -> list[dict[str, Any]]:
    conn = get_conn()
    rows = conn.execute(
        """
        SELECT agent, user_msg, bot_reply, timestamp
        FROM chat_history
        WHERE user_id=?
        ORDER BY id DESC
        LIMIT ?
        """,
        (user_id, limit),
    ).fetchall()
    conn.close()
    return [{"agent": r[0], "user": r[1], "bot": r[2], "time": r[3]} for r in rows]


def record_transactions(
    user_id: str,
    transactions: Iterable[dict[str, Any]],
) -> None:
    # Each item should contain: type, amount, description
    conn = get_conn()
    now = datetime.utcnow().isoformat()
    for tx in transactions:
        conn.execute(
            """
            INSERT INTO transactions (user_id, type, amount, description, timestamp)
            VALUES (?,?,?,?,?)
            """,
            (user_id, tx.get("type"), float(tx.get("amount", 0)), tx.get("description", ""), now),
        )
    conn.commit()
    conn.close()


def compute_weekly_cashflow(user_id: str) -> dict[str, float]:
    end = datetime.utcnow()
    start = end - timedelta(days=7)

    conn = get_conn()
    rows = conn.execute(
        """
        SELECT type, amount
        FROM transactions
        WHERE user_id=?
          AND timestamp >= ?
        """,
        (user_id, start.isoformat()),
    ).fetchall()
    conn.close()

    income = 0.0
    expense = 0.0
    for tx_type, amount in rows:
        if str(tx_type).lower() in {"credit", "income"}:
            income += float(amount)
        else:
            expense += float(amount)

    return {
        "weekly_income": income,
        "weekly_expense": expense,
        "weekly_savings": income - expense,
    }


def count_risk_alerts(user_id: str) -> int:
    conn = get_conn()
    rows = conn.execute(
        """
        SELECT COUNT(*)
        FROM chat_history
        WHERE user_id=?
          AND agent='riskguard'
          AND bot_reply LIKE '%DANGER%'
        """,
        (user_id,),
    ).fetchone()
    conn.close()
    return int(rows[0] if rows else 0)


def compute_dashboard(user_id: str) -> dict[str, Any]:
    cash = compute_weekly_cashflow(user_id)
    risk_alerts = count_risk_alerts(user_id)

    # Simple derived fields for now (can be improved later).
    budget_status = "On Track" if cash["weekly_savings"] >= 0 else "Review Expenses"
    recommended_product = "PM Suraksha Bima - Rs.20/year insurance"
    tip_of_day = "Save Rs.50 today = Rs.1,500 this month!"

    return {
        "user_id": user_id,
        "weekly_income": int(cash["weekly_income"]),
        "weekly_expense": int(cash["weekly_expense"]),
        "weekly_savings": int(cash["weekly_savings"]),
        "risk_alerts": risk_alerts,
        "budget_status": budget_status,
        "recommended_product": recommended_product,
        "tip_of_day": tip_of_day,
    }

