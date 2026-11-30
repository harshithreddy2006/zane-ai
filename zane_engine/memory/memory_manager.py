# Memory Manager (placeholder)

class MemoryManager:
    """Placeholder for the memory subsystem.

    In later phases this will provide:
    * Short‑term (session) memory
    * Long‑term (MongoDB) storage
    * Semantic vector retrieval
    For now it only stores a simple in‑memory dict keyed by session_id.
    """

    def __init__(self):
        self.store = {}

    def get(self, session_id: str):
        return self.store.get(session_id, {})

    def set(self, session_id: str, data):
        self.store[session_id] = data
