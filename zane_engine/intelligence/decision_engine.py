# Decision Engine

from typing import Dict, Any, List, Optional

class DecisionEngine:
    """Selects the appropriate agent or tool for a given planned task.

    For Phase 2 we implement a very simple rule‑based mapper:
    * ``discover_jobs`` → ``dummy_fetch_jobs`` tool
    * ``parse_resume``   → (future ``resume_agent`` – not yet implemented)
    * ``list_user_jobs`` → (future ``job_agent``)
    The engine can be extended later with LLM‑driven reasoning.
    """

    def __init__(self):
        # Mapping of task name → (tool_name, optional agent_name)
        self.task_map: Dict[str, Dict[str, Optional[str]]] = {
            "discover_jobs": {"tool": "search_jobs", "agent": None},
            "parse_resume": {"tool": None, "agent": "resume_agent"},
            "list_user_jobs": {"tool": None, "agent": "job_agent"},
        }

    def select(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Return the execution target for a task.

        Returns a dict with keys ``tool`` and ``agent`` (one of them may be ``None``).
        """
        name = task.get("name")
        mapping = self.task_map.get(name, {"tool": None, "agent": None})
        return mapping
