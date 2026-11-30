# Resume Agent – parses PDF/DOCX resumes

import re
from typing import Dict, Any, List

# PDF parsing – PyMuPDF (fitz)
try:
    import fitz  # type: ignore
except ImportError:
    raise ImportError("PyMuPDF (fitz) is required for PDF resume parsing. Install via 'pip install pymupdf'.")

# DOCX parsing – python-docx
try:
    import docx  # type: ignore
except ImportError:
    raise ImportError("python-docx is required for DOCX resume parsing. Install via 'pip install python-docx'.")


class ResumeAgent:
    """Specialist agent that extracts structured information from a resume file.

    Expected ``params``:
    ```json
    {"file_path": "C:/path/to/resume.pdf"}
    ```
    It returns a dictionary with keys ``education``, ``skills``, ``experience`` and ``metadata``.
    The implementation is intentionally simple – it extracts raw text, then uses
    regular expressions to locate common sections.
    """

    SECTION_HEADERS = ["education", "experience", "skills", "projects", "certifications"]

    EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}")
    PHONE_RE = re.compile(r"(\\+?\d{1,3}[\s-]?)?(\\(?\d{3}\\)?[\s-]?\d{3}[\s-]?\d{4})")

    def __init__(self):
        pass

    # -----------------------------------------------------------------
    # Public entry point used by the tool registry
    # -----------------------------------------------------------------
    def run(self, params: Dict[str, Any]) -> Dict[str, Any]:
        file_path = params.get("file_path")
        if not file_path:
            return {"error": "Missing 'file_path' parameter"}
        try:
            raw_text = self._extract_text(file_path)
        except Exception as exc:
            return {"error": f"Failed to read resume: {exc}"}

        # Basic extraction
        emails = self.EMAIL_RE.findall(raw_text)
        phones = self.PHONE_RE.findall(raw_text)
        # Flatten phone tuples
        phones = [" ".join(filter(None, p)).strip() for p in phones]

        sections = self._split_into_sections(raw_text)
        return {
            "metadata": {
                "emails": list(set(emails)),
                "phones": list(set(phones)),
            },
            "sections": sections,
        }

    # -----------------------------------------------------------------
    # Helpers
    # -----------------------------------------------------------------
    def _extract_text(self, path: str) -> str:
        lower = path.lower()
        if lower.endswith('.pdf'):
            doc = fitz.open(path)
            text = "\n".join(page.get_text() for page in doc)
            doc.close()
            return text
        if lower.endswith('.docx'):
            doc = docx.Document(path)
            return "\n".join(p.text for p in doc.paragraphs)
        raise ValueError('Unsupported file type – only .pdf and .docx are accepted')

    def _split_into_sections(self, text: str) -> Dict[str, str]:
        # Very naive splitter – looks for header lines matching known sections.
        lines = text.split('\n')
        current = None
        sections: Dict[str, List[str]] = {h: [] for h in self.SECTION_HEADERS}
        for line in lines:
            stripped = line.strip().lower()
            if stripped in self.SECTION_HEADERS:
                current = stripped
                continue
            if current:
                sections[current].append(line)
        # Collapse lists into single strings
        return {k: "\n".join(v).strip() for k, v in sections.items() if v}

# ---------------------------------------------------------------------
# Register the agent as a tool so the orchestrator can call it.
# ---------------------------------------------------------------------
from ..tools.tool_registry import registry as tool_registry

def resume_parse_tool(params: Dict[str, Any]):
    agent = ResumeAgent()
    return agent.run(params)

# Register under a clear name
tool_registry.register("resume_parse", resume_parse_tool, description="Parse a PDF or DOCX resume and extract structured sections.")
