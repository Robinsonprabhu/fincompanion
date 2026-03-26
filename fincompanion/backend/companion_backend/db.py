import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Iterable, Optional

from companion_backend.mongo_client import get_mongo_collection, use_mongo
from companion_backend.agents.cashflow import CashflowAgent
from companion_backend.agents.product import ProductAgent
from companion_backend.agents.riskguard import RiskGuardAgent
from companion_backend.agents.education import EducationAgent


def get_backend_dir() -> Path:
    # companion_backend/db.py -> companion_backend -> backend
    return Path(__file__).resolve().parents[2]


def get_db_path() -> Path:
    return Path(get_backend_dir() / "fincompanion.db")


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(str(get_db_path()))
    return conn


_db_initialized = False


def init_db() -> None:
    """
    Initialize DB objects.

    - If `MONGODB_URI` is set: use MongoDB collections with indexes.
    - Else: use the existing SQLite file (keeps the app runnable without Mongo).
    """
    global _db_initialized
    if _db_initialized:
        return

    if use_mongo():
        # MongoDB: ensure indexes for faster queries.
        chat = get_mongo_collection("chat_history")
        tx = get_mongo_collection("transactions")
        chat.create_index([("user_id", 1), ("timestamp", -1)], name="chat_user_timestamp_idx")
        chat.create_index([("user_id", 1), ("agent", 1)], name="chat_user_agent_idx")
        tx.create_index([("user_id", 1), ("timestamp", -1)], name="tx_user_timestamp_idx")
        _db_initialized = True
        return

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
    _db_initialized = True


def save_chat_history(
    user_id: str,
    agent: str,
    user_msg: str,
    bot_reply: str,
    timestamp: Optional[str] = None,
) -> None:
    if timestamp is None:
        ts = datetime.utcnow()
    else:
        # Keep compatibility with the old SQLite signature that passed strings.
        # For Mongo we store Date objects when possible.
        try:
            ts = datetime.fromisoformat(timestamp)
        except Exception:
            ts = datetime.utcnow()

    if use_mongo():
        chat = get_mongo_collection("chat_history")
        chat.insert_one(
            {
                "user_id": user_id,
                "agent": agent,
                "user_msg": user_msg,
                "bot_reply": bot_reply,
                "timestamp": ts,
            }
        )
        return

    conn = get_conn()
    conn.execute(
        """
        INSERT INTO chat_history (user_id, agent, user_msg, bot_reply, timestamp)
        VALUES (?,?,?,?,?)
        """,
        (user_id, agent, user_msg, bot_reply, ts.isoformat()),
    )
    conn.commit()
    conn.close()


def fetch_recent_history(user_id: str, limit: int = 20) -> list[dict[str, Any]]:
    if use_mongo():
        chat = get_mongo_collection("chat_history")
        rows = list(
            chat.find(
                {"user_id": user_id},
                {"_id": 0, "agent": 1, "user_msg": 1, "bot_reply": 1, "timestamp": 1},
            )
            .sort("timestamp", -1)
            .limit(limit)
        )
        return [
            {"agent": r.get("agent"), "user": r.get("user_msg"), "bot": r.get("bot_reply"), "time": r.get("timestamp").isoformat() if r.get("timestamp") else None}
            for r in rows
        ]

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
    if use_mongo():
        tx_col = get_mongo_collection("transactions")
        now = datetime.utcnow()
        docs = []
        for tx in transactions:
            docs.append(
                {
                    "user_id": user_id,
                    "type": tx.get("type"),
                    "amount": float(tx.get("amount", 0)),
                    "description": tx.get("description", ""),
                    "timestamp": now,
                }
            )
        if docs:
            tx_col.insert_many(docs)
        return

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

    if use_mongo():
        rows = list(
            get_mongo_collection("transactions")
            .find({"user_id": user_id, "timestamp": {"$gte": start, "$lte": end}}, {"_id": 0, "type": 1, "amount": 1})
        )
        # Normalize to the old tuple shape.
        norm_rows: list[tuple[Any, Any]] = [(r.get("type"), r.get("amount", 0)) for r in rows]
    else:
        conn = get_conn()
        norm_rows = conn.execute(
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
    for tx_type, amount in norm_rows:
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
    if use_mongo():
        chat = get_mongo_collection("chat_history")
        return int(
            chat.count_documents(
                {
                    "user_id": user_id,
                    "agent": "riskguard",
                    "bot_reply": {"$regex": "DANGER", "$options": "i"},
                }
            )
        )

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
    
    # Inject mock data if 0 to show realistic dashboard
    income = cash["weekly_income"] if cash["weekly_income"] > 0 else 15000
    expense = cash["weekly_expense"] if cash["weekly_expense"] > 0 else 8500

    # 1. Cashflow Agent
    cashflow_out = CashflowAgent().run_dashboard(
        income=income, 
        expense=expense
    )
    
    # 2. Risk Guard Agent
    recent_history = fetch_recent_history(user_id, limit=20)
    recent_texts = [msg["user"] for msg in recent_history if msg["user"]]
    if not recent_texts:
        # Inject the mock scam message as requested by user
        recent_texts = ["Alert: Your KYC will expire! Click bit.ly/update-kyc and share OTP 4521 to avoid account block."]
    
    risk_out = RiskGuardAgent().run_dashboard(recent_texts)
    
    # 3. Product Match Agent
    prod_out = ProductAgent().run_dashboard(
        safe_saving_target=cashflow_out.data["safe_saving_target"]
    )
    
    # 4. Education Agent
    edu_out = EducationAgent().run_dashboard(
        affordability_status=cashflow_out.data["affordability_status"], 
        has_risk=(risk_out.data["status"] == "DANGER")
    )

    return {
        "user_profile": {
            "name": "Robin",
            "bank": "HDFC Bank",
            "balance": 12450
        },
        "todays_action": {
            "emi_deadline": "Tomorrow, 5:00 PM",
            "emi_deadline_ta": "நாளை, மாலை 5:00 மணி",
            "emi_amount": 2500,
            "status": "Pending",
            "status_ta": "நிலுவையில் உள்ளது",
            "recent_paid": "Electricity Bill (₹800)",
            "recent_paid_ta": "மின்சார கட்டணம் (₹800)"
        },
        "user_id": user_id,
        "cashflow": cashflow_out.data,
        "riskguard": risk_out.data,
        "product": prod_out.data,
        "education": edu_out.data
    }

