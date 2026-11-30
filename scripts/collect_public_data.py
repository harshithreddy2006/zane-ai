# scripts/collect_public_data.py
"""Utility to download open‑source resume and job‑posting datasets and load them into MongoDB.

The script performs three steps:
1. Clone the public GitHub repositories (or download zip archives).
2. Walk the cloned directories, read each file (PDF, DOCX, or plain text) and extract raw text.
3. Insert the raw text together with minimal metadata into MongoDB collections:
   * `zane_ai.resumes`
   * `zane_ai.jobs`

The script is safe to run repeatedly – it will upsert documents using a hash of the file
content as the `_id` field, preventing duplicates.

**Prerequisites**
- `git` must be on the PATH (used for `git clone`).
- Python packages: `pymongo`, `tqdm`, `fitz` (PyMuPDF), `python-docx`.
- MongoDB server running locally (default URI from `config.yaml`).
"""

import os
import hashlib
import subprocess
import json
from pathlib import Path
from tqdm import tqdm
import fitz  # PyMuPDF
import docx
from pymongo import MongoClient
from ..config import CONFIG

# ---------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------

def _file_hash(path: Path) -> str:
    """Return a SHA‑256 hash of the file contents – used as a stable `_id`."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def _read_pdf(path: Path) -> str:
    doc = fitz.open(str(path))
    text = "\n".join(page.get_text() for page in doc)
    doc.close()
    return text


def _read_docx(path: Path) -> str:
    d = docx.Document(str(path))
    return "\n".join(p.text for p in d.paragraphs)


def _read_txt(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def _extract_text(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        return _read_pdf(path)
    if path.suffix.lower() == ".docx":
        return _read_docx(path)
    if path.suffix.lower() in {".txt", ".md"}:
        return _read_txt(path)
    return ""

# ---------------------------------------------------------------------
# Main loader
# ---------------------------------------------------------------------

def load_dataset(repo_url: str, target_dir: Path, collection_name: str):
    """Clone a repo (if not present) and load all supported files into MongoDB.

    Args:
        repo_url: HTTPS URL of a public GitHub repo.
        target_dir: Directory where the repository will be cloned.
        collection_name: MongoDB collection name (e.g., ``resumes`` or ``jobs``).
    """
    if not target_dir.exists():
        print(f"Cloning {repo_url} → {target_dir}")
        subprocess.check_call(["git", "clone", "--depth", "1", repo_url, str(target_dir)])
    else:
        print(f"Repository already present at {target_dir}, pulling latest changes…")
        subprocess.check_call(["git", "-C", str(target_dir), "pull"])

    client = MongoClient(CONFIG.mongodb.uri)
    db = client[CONFIG.mongodb.database]
    coll = db[collection_name]

    for root, _, files in os.walk(target_dir):
        for fname in files:
            path = Path(root) / fname
            if path.suffix.lower() not in {".pdf", ".docx", ".txt", ".md"}:
                continue
            doc_id = _file_hash(path)
            if coll.find_one({"_id": doc_id}):
                continue  # already stored
            raw = _extract_text(path)
            if not raw.strip():
                continue
            doc = {
                "_id": doc_id,
                "filename": str(path.relative_to(target_dir)),
                "source_repo": repo_url,
                "raw_text": raw,
                "length": len(raw),
            }
            coll.insert_one(doc)

# ---------------------------------------------------------------------
# Execution entry point
# ---------------------------------------------------------------------
if __name__ == "__main__":
    BASE = Path(__file__).parent.parent / "data"
    BASE.mkdir(parents=True, exist_ok=True)

    # Example public datasets – feel free to add more URLs.
    RESUME_REPO = "https://github.com/awesome-resumes/awesome-resumes.git"
    JOB_REPO = "https://github.com/nikhiljohn10/Jobs.git"

    load_dataset(RESUME_REPO, BASE / "awesome-resumes", "resumes")
    load_dataset(JOB_REPO, BASE / "Jobs", "jobs")

    print("Data ingestion complete.")
