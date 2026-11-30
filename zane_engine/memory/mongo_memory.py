# Memory subsystem – MongoDB connection

from pymongo import MongoClient
from ..config import CONFIG

class MongoMemory:
    """Basic MongoDB wrapper for storing JSON blobs.

    Collections used:
    * ``sessions`` – per‑session data (intent, plan, results)
    * ``vectors``  – stores vector embeddings for semantic search
    """

    def __init__(self):
        self.client = MongoClient(CONFIG.mongodb.uri)
        self.db = self.client[CONFIG.mongodb.database]
        self.sessions = self.db["sessions"]
        self.vectors = self.db["vectors"]

    # -----------------------------------------------------------------
    # Session storage
    # -----------------------------------------------------------------
    def save_session(self, session_id: str, data: dict):
        self.sessions.replace_one({"_id": session_id}, {"_id": session_id, "data": data}, upsert=True)

    def load_session(self, session_id: str):
        doc = self.sessions.find_one({"_id": session_id})
        return doc["data"] if doc else None

    # -----------------------------------------------------------------
    # Vector storage (very simple – each doc contains an ``embedding`` list)
    # -----------------------------------------------------------------
    def store_vector(self, key: str, embedding: list[float], metadata: dict = None):
        entry = {"_id": key, "embedding": embedding, "metadata": metadata or {}}
        self.vectors.replace_one({"_id": key}, entry, upsert=True)

    def get_vector(self, key: str):
        doc = self.vectors.find_one({"_id": key})
        return doc["embedding"] if doc else None

    def list_vectors(self):
        return [doc["_id"] for doc in self.vectors.find({})]
