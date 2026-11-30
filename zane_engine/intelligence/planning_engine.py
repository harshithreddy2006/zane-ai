# Planning Engine

from typing import Dict, Any, List

class PlanningEngine:
    """Very simple planner for Phase 1.

    It receives the intent JSON from ``IntentEngine`` and translates it into a
    list of primitive tasks. Each task is a dictionary with a ``name`` and an
    optional ``params`` field. In a full implementation this would become a DAG
    with dependencies, priorities, etc.; for now we emit a flat list.
    """

    def __init__(self):
        pass

    def plan(self, intent: Dict[str, Any]) -> List[Dict[str, Any]]:
        action = intent.get("action")
        params = intent.get("parameters", {})
        if action == "find_internship":
            return [{"name": "discover_jobs", "params": params}]
        if action == "analyse_resume":
            return [{"name": "parse_resume", "params": params}]
        if action == "list_jobs":
            return [{"name": "list_user_jobs", "params": params}]
        # fallback – echo intent as a single generic task
        return [{"name": "generic_task", "params": intent}]
