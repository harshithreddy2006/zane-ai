# Updated Intent Engine – uses local LLM for few‑shot intent parsing

import json
from typing import Dict, Any, List

from ..inference.local_model import LocalModel
from ..config import CONFIG


class IntentEngine:
    """Intent engine that first tries a few‑shot LLM prompt.

    If the model fails to produce a valid JSON structure, it falls back to the
    original rule‑based parser (kept for robustness).
    """

    # Minimal few‑shot examples – you can extend these later.
    FEW_SHOT_PROMPT = """
You are a strict JSON formatter for a placement‑assistant system.
Given a user request, return a JSON object with two keys:
  \"action\": one of [\"find_internship\", \"analyse_resume\", \"list_jobs\", \"unknown\"],
  \"parameters\": {\"student_id\": <string>, \"domain\": <string>, \"location\": <string>}
Only include keys that appear in the request. Omit any key that is not mentioned.
Examples:
User: \"find_internship student_id=123 domain=AI\"
=> {\"action\": \"find_internship\", \"parameters\": {\"student_id\": \"123\", \"domain\": \"AI\"}}
User: \"analyse_resume student_id=456\"
=> {\"action\": \"analyse_resume\", \"parameters\": {\"student_id\": \"456\"}}
User: \"list_jobs student_id=789\"
=> {\"action\": \"list_jobs\", \"parameters\": {\"student_id\": \"789\"}}
User: \"what's the weather?\"
=> {\"action\": \"unknown\", \"parameters\": {}}
Now parse the following request:
"""

    def __init__(self):
        self.model = LocalModel()
        # deterministic fallback actions
        self.supported_actions = {
            "find_internship": ["student_id", "domain", "location"],
            "analyse_resume": ["student_id"],
            "list_jobs": ["student_id", "location"],
        }

    def _parse_with_model(self, user_input: str) -> Dict[str, Any]:
        prompt = self.FEW_SHOT_PROMPT + "\n" + user_input.strip()
        try:
            resp = self.model.generate(prompt)
            if isinstance(resp, dict) and "action" in resp:
                return resp
            # If model returned raw text, try to parse JSON string
            if isinstance(resp, dict) and "raw_text" in resp:
                return json.loads(resp["raw_text"])  # may raise
        except Exception:
            pass
        return {}

    def _fallback_rule(self, user_input: str) -> Dict[str, Any]:
        tokens = user_input.strip().lower().split()
        if not tokens:
            return {"action": None, "parameters": {}}
        action = tokens[0]
        params = {}
        for token in tokens[1:]:
            if "=" in token:
                k, v = token.split("=", 1)
                params[k] = v
        if action not in self.supported_actions:
            return {"action": "unknown", "parameters": params}
        allowed = set(self.supported_actions[action])
        filtered = {k: v for k, v in params.items() if k in allowed}
        return {"action": action, "parameters": filtered}

    def interpret(self, user_input: str) -> Dict[str, Any]:
        # Try LLM first
        result = self._parse_with_model(user_input)
        if result:
            return result
        # Fallback to rule‑based parser
        return self._fallback_rule(user_input)
