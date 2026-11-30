# LocalModel stub for offline LLM calls

import json
import re
from typing import Any, Dict

class LocalModel:
    """A very small stub that pretends to be a local LLM.

    It parses the prompt looking for the *user request* line (the text after
    the marker "Now parse the following request:") and returns a JSON dict that
    matches the format expected by ``IntentEngine``.

    In a real deployment you would replace this with a call to an actual
    locally‑hosted model (e.g. Ollama or llamacpp). For now it simply extracts
    the action and key‑value pairs using a lightweight regex, mirroring the
    rule‑based fallback.
    """

    def _fallback_parse(self, request: str) -> Dict[str, Any]:
        tokens = request.strip().lower().split()
        if not tokens:
            return {"action": None, "parameters": {}}
        action = tokens[0]
        params = {}
        for token in tokens[1:]:
            if "=" in token:
                k, v = token.split("=", 1)
                params[k] = v
        supported = {
            "find_internship": ["student_id", "domain", "location"],
            "analyse_resume": ["student_id"],
            "list_jobs": ["student_id", "location"],
        }
        if action not in supported:
            return {"action": "unknown", "parameters": params}
        allowed = set(supported[action])
        filtered = {k: v for k, v in params.items() if k in allowed}
        return {"action": action, "parameters": filtered}

    def generate(self, prompt: str) -> Dict[str, Any]:
        # The prompt ends with a newline and then the user request.
        # Find the last line that is not empty.
        lines = [ln for ln in prompt.splitlines() if ln.strip()]
        user_line = lines[-1] if lines else ""
        # Try to extract a JSON block if the LLM already responded with one.
        try:
            # Look for a JSON substring in the user_line.
            json_match = re.search(r"\{.*\}", user_line)
            if json_match:
                return json.loads(json_match.group(0))
        except Exception:
            pass
        # Fallback to simple rule‑based parsing.
        return self._fallback_parse(user_line)
