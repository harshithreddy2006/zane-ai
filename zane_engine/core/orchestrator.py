import json
import uuid
from typing import Any, Dict, List

# Lazy imports to avoid heavy startup cost
from ..intelligence.intent_engine import IntentEngine
from ..intelligence.planning_engine import PlanningEngine
from ..intelligence.decision_engine import DecisionEngine
from ..tools.tool_registry import registry as tool_registry
from ..memory.mongo_memory import MongoMemory


class Orchestrator:
    """Main entry point – runs the full pipeline and returns final results."""

    def __init__(self):
        self.session_id = str(uuid.uuid4())
        self.intent_engine = IntentEngine()
        self.planning_engine = PlanningEngine()
        self.decision_engine = DecisionEngine()
        self.tool_registry = tool_registry
        self.memory = MongoMemory()

    def handle_request(self, user_input: str) -> Dict[str, Any]:
        """Process a raw user request and return a structured response.

        Steps:
        1. Interpret intent → ``self.intent_engine.interpret``
        2. Plan tasks   → ``self.planning_engine.plan``
        3. Execute plan → ``self.execute_plan``
        4. Persist session data in MongoDB
        """
        intent = self.intent_engine.interpret(user_input)
        plan = self.planning_engine.plan(intent)
        results = self.execute_plan(plan)

        # Persist the session record
        session_record = {
            "intent": intent,
            "plan": plan,
            "results": results,
        }
        self.memory.save_session(self.session_id, session_record)

        return {
            "session_id": self.session_id,
            "intent": intent,
            "plan": plan,
            "results": results,
        }

    def execute_plan(self, plan: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Execute each planned task using the DecisionEngine mapping.

        Returns a list of task execution records.
        """
        outputs: List[Dict[str, Any]] = []
        for task in plan:
            mapping = self.decision_engine.select(task)
            tool_name = mapping.get("tool")
            agent_name = mapping.get("agent")

            if tool_name:
                try:
                    result = self.tool_registry.run(tool_name, task.get("params", {}))
                except Exception as exc:
                    result = {"error": str(exc)}
                outputs.append({"task": task, "tool": tool_name, "result": result})
            elif agent_name:
                # Placeholder for future agents – report not implemented.
                outputs.append({"task": task, "agent": agent_name, "result": {"status": "not_implemented"}})
            else:
                outputs.append({"task": task, "result": {"error": "no tool or agent mapped"}})
        return outputs


if __name__ == "__main__":
    import sys
    inp = sys.stdin.read().strip() or " ".join(sys.argv[1:])
    orch = Orchestrator()
    print(json.dumps(orch.handle_request(inp), indent=2))
