import os
from typing import Optional

try:
    from pymongo import MongoClient
except Exception:  # pragma: no cover
    MongoClient = None  # type: ignore

_mongo_client: Optional["MongoClient"] = None


def _mongo_uri() -> str:
    return (os.getenv("MONGODB_URI", "") or "").strip()


def use_mongo() -> bool:
    return bool(_mongo_uri())


def get_mongo_client():
    """.0
    Lazily create a MongoDB client.
    Requires `MONGODB_URI` env var to be set.
    """
    global _mongo_client
    if _mongo_client is not None:
        return _mongo_client

    if MongoClient is None:
        raise RuntimeError("pymongo is not installed. Please install dependencies.")

    uri = _mongo_uri()
    if not uri:
        raise RuntimeError("Missing env var MONGODB_URI for MongoDB operations.")

    # Keep server selection timeout short for better startup/preview behavior.
    timeout_ms = int(os.getenv("MONGODB_SERVER_SELECTION_TIMEOUT_MS", "3000"))
    _mongo_client = MongoClient(uri, serverSelectionTimeoutMS=timeout_ms)
    return _mongo_client


def get_mongo_db():
    db_name = (os.getenv("MONGODB_DB_NAME", "finsathi") or "").strip() or "finsathi"
    return get_mongo_client()[db_name]


def get_mongo_collection(collection_name: str):
    return get_mongo_db()[collection_name]

