# ZANE AI

An autonomous multi‑agent placement intelligence system built with locally hosted models.

## Overview
This repository implements a custom agent framework, specialized agents for resume analysis, job discovery, matching, interview preparation, and more. It runs entirely on local hardware without external LLM APIs.

## Project Structure
```
zane_ai/
├─ zane_engine/
│  ├─ core/
│  │   ├─ orchestrator.py
│  │   ├─ state_manager.py
│  │   └─ agent_runtime.py
│  ├─ intelligence/
│  │   ├─ intent_engine.py
│  │   ├─ planning_engine.py
│  │   └─ decision_engine.py
│  ├─ agents/   # specialist agents will live here
│  ├─ tools/    # tool implementations
│  ├─ memory/   # memory back‑ends
│  └─ workflows/ # persistent workflow engine
├─ frontend/   # React UI (to be added later)
└─ docs/       # documentation
```

## Getting Started
1. Ensure you have Python 3.10+, **Ollama** or **llama.cpp** installed.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the core orchestrator:
   ```bash
   python -m zane_engine.core.orchestrator
   ```
