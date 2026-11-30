# Tool Registry

from typing import Callable, Dict, Any, List

class ToolRegistry:
    """Central registry for callable tools.

    Tools are regular Python callables that accept a dictionary of parameters and
    return a JSON‑serialisable result. The registry enforces a simple schema so
    that the orchestration layer can invoke tools safely.
    """

    def __init__(self):
        self._tools: Dict[str, Callable[[Dict[str, Any]], Any]] = {}
        self._descriptions: Dict[str, str] = {}

    def register(self, name: str, func: Callable[[Dict[str, Any]], Any], description: str = ""):
        """Register a tool.

        Args:
            name: Unique identifier used in task specifications.
            func: Callable that receives a ``dict`` of parameters.
            description: Human‑readable description for documentation.
        """
        if name in self._tools:
            raise ValueError(f"Tool '{name}' is already registered")
        self._tools[name] = func
        self._descriptions[name] = description

    def run(self, name: str, params: Dict[str, Any] = None) -> Any:
        """Execute a registered tool.

        Returns the tool's result or raises ``KeyError`` if the tool is unknown.
        """
        if name not in self._tools:
            raise KeyError(f"Tool '{name}' not found in registry")
        if params is None:
            params = {}
        return self._tools[name](params)

    def list_tools(self) -> List[Dict[str, str]]:
        """Return a list of registered tools with their descriptions."""
        return [{"name": n, "description": self._descriptions.get(n, "")} for n in self._tools]

# Example dummy tool used in Phase 1
def dummy_fetch_jobs(params: Dict[str, Any]) -> Dict[str, Any]:
    """Return a static list of job entries.

    In a full implementation this would query a database or external API.
    """
    domain = params.get("domain", "general")
    return {
        "domain": domain,
        "jobs": [
            {"title": "AI Intern", "company": "Acme Corp", "location": "Remote"},
            {"title": "Data Science Intern", "company": "Beta Ltd", "location": "Hybrid"},
        ],
    }

# Register the dummy tool when the module is imported.
registry = ToolRegistry()
registry.register("dummy_fetch_jobs", dummy_fetch_jobs, description="Fetch a static list of internship jobs for a given domain")

# New job search tool that queries MongoDB
def search_jobs(params: Dict[str, Any]) -> Dict[str, Any]:
    """Query the MongoDB `jobs` collection using optional filters.

    Parameters may include:
        - domain: string, filter job titles/description containing this term
        - location: string, filter by location field
        - keywords: list of strings, any of which must appear in title or description
    Returns a list of matching job dicts (title, company, location, snippet).
    """
    from ..memory.mongo_memory import MongoMemory
    mm = MongoMemory()
    collection = mm.db["jobs"]
    query = {}
    if "domain" in params:
        query["$text"] = {"$search": params["domain"]}
    if "location" in params:
        query["location"] = {"$regex": params["location"], "$options": "i"}
    if "keywords" in params:
        kw_regex = "|".join(params["keywords"])
        query["$or"] = [
            {"title": {"$regex": kw_regex, "$options": "i"}},
            {"description": {"$regex": kw_regex, "$options": "i"}},
        ]
    results = list(collection.find(query).limit(10))
    jobs = []
    for r in results:
        jobs.append({
            "title": r.get("title", ""),
            "company": r.get("company", ""),
            "location": r.get("location", ""),
            "snippet": r.get("description", "")[:200],
        })
    return {"query": params, "jobs": jobs}

# Register the new tool
registry.register("search_jobs", search_jobs, description="Search MongoDB jobs collection with optional filters")
