from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from companion_backend.mongo_client import get_mongo_collection, get_mongo_db, use_mongo


def init_profile_db() -> None:
    """
    Create indexes for the profiles collection (MongoDB only).
    """
    if not use_mongo():
        return
    profiles = get_mongo_collection("profiles")
    profiles.create_index("user_id", unique=True, name="profiles_user_id_unique_idx")


def upsert_profile(
    user_id: str,
    name: Optional[str] = None,
    bank_name: Optional[str] = None,
    account_type: Optional[str] = None,
    preferred_agent: str = "auto",
) -> None:
    if not use_mongo():
        # SQLite fallback: persists name + bank locally
        try:
            from companion_backend.db import get_conn
            conn = get_conn()
            conn.execute("""
                CREATE TABLE IF NOT EXISTS user_profiles (
                    user_id TEXT PRIMARY KEY,
                    name TEXT, bank_name TEXT, account_type TEXT, preferred_agent TEXT
                )
            """)
            conn.execute("""
                INSERT INTO user_profiles (user_id, name, bank_name, account_type, preferred_agent)
                VALUES (?,?,?,?,?)
                ON CONFLICT(user_id) DO UPDATE SET
                    name=excluded.name, bank_name=excluded.bank_name,
                    account_type=excluded.account_type, preferred_agent=excluded.preferred_agent
            """, (user_id, name, bank_name, account_type, preferred_agent))
            conn.commit()
            conn.close()
        except Exception:
            pass
        return

    profiles = get_mongo_collection("profiles")
    now = datetime.utcnow()

    bank_details: dict[str, Any] = {}
    if bank_name is not None:
        bank_details["bank_name"] = bank_name.strip()
    if account_type is not None:
        bank_details["account_type"] = account_type.strip()

    pref = (preferred_agent or "auto").strip().lower()
    if pref not in {"auto", "cashflow", "riskguard", "product", "education", "budget", "merchant"}:
        pref = "auto"

    doc = {
        "user_id": user_id,
        "name": name,
        "bank_details": bank_details,
        "preferences": {"preferred_agent": pref},
        "updated_at": now,
    }

    # Set created_at only on first insert.
    profiles.update_one(
        {"user_id": user_id},
        {"$set": doc, "$setOnInsert": {"created_at": now}},
        upsert=True,
    )


def fetch_profile(user_id: str) -> Optional[dict[str, Any]]:
    if not use_mongo():
        return None

    profiles = get_mongo_collection("profiles")
    doc = profiles.find_one({"user_id": user_id})
    if not doc:
        return None

    doc.pop("_id", None)
    return doc

