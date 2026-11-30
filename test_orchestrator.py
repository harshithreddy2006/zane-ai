# Test script for Zane Engine orchestrator

import json
from zane_engine.core.orchestrator import Orchestrator

def main():
    # Example request aligning with the new search_jobs tool
    user_input = "find_internship student_id=123 domain=AI location=Remote"
    orch = Orchestrator()
    result = orch.handle_request(user_input)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
