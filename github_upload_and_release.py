# -*- coding: utf-8 -*-
"""
Upload the entire Zane‑AI project to a GitHub repository,
create a zip archive, make a GitHub release, and attach the zip
as a downloadable asset.

All HTTP work is done with the Python standard library (urllib.request),
which now respects the http_proxy / https_proxy environment variables.
"""

import os, sys, json, base64, time, zipfile
from pathlib import Path
from urllib import request, parse, error
# import requests removed – using urllib only

# ----------------------------------------------------------------------
# Proxy configuration – use default opener (no explicit proxy). urllib will
# automatically pick up http_proxy/https_proxy from the environment if set.
# ----------------------------------------------------------------------
# No custom opener – urllib will use environment proxies automatically

# ----------------------------------------------------------------------
# Helper: GitHub Contents API – create or update a file in the repo
# ----------------------------------------------------------------------
def github_put_file(owner, repo, path, content_bytes, pat, branch="main"):
    """Create or update a file via the GitHub Contents API.
    Returns the SHA of the created/updated file.
    """
    url = f"https://api.github.com/repos/{owner}/{repo}/contents/{parse.quote(path)}"
    # Try to get existing SHA (if the file already exists)
    try:
        with request.urlopen(request.Request(url, headers={"Authorization": f"token {pat}"})) as resp:
            existing = json.load(resp)
            sha = existing.get("sha")
    except error.HTTPError as e:
        if e.code == 404:
            sha = None  # file does not exist yet
        else:
            raise

    payload = {
        "message": f"Add {path}",
        "content": base64.b64encode(content_bytes).decode("utf-8"),
        "branch": branch,
    }
    if sha:
        payload["sha"] = sha
    data = json.dumps(payload).encode("utf-8")
    req = request.Request(
        url,
        data=data,
        method="PUT",
        headers={
            "Authorization": f"token {pat}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
        },
    )
    with request.urlopen(req) as resp:
        result = json.load(resp)
        return result["content"]["sha"]

# ----------------------------------------------------------------------
# Helper: Create a GitHub release and upload a zip asset
# ----------------------------------------------------------------------
def create_release_and_upload(owner, repo, tag, zip_path, pat):
    """Create (or reuse) a release and upload the zip as an asset. Returns the asset URL."""
    api_base = f"https://api.github.com/repos/{owner}/{repo}"
    headers = {
        "Authorization": f"token {pat}",
        "Accept": "application/vnd.github+json",
    }
    # --- create release -------------------------------------------------
    release_payload = {
        "tag_name": tag,
        "name": f"Release {tag}",
        "body": "Automated Zane AI release",
        "draft": False,
        "prerelease": False,
    }
    release_url = f"{api_base}/releases"
    data = json.dumps(release_payload).encode("utf-8")
    req = request.Request(release_url, data=data, method="POST", headers=headers)
    try:
        with request.urlopen(req) as resp:
            release = json.load(resp)
    except error.HTTPError as e:
        # 422 means a release with this tag already exists – fetch it
        if e.code == 422:
            with request.urlopen(request.Request(f"{api_base}/releases", headers=headers)) as resp:
                releases = json.load(resp)
                release = next((r for r in releases if r["tag_name"] == tag), None)
                if not release:
                    raise RuntimeError(f"Release with tag {tag} not found and could not be created.")
        else:
            raise
    upload_url = release["upload_url"].split("{")[0]
    # --- upload asset ---------------------------------------------------
    with open(zip_path, "rb") as f:
        asset_data = f.read()
    asset_req = request.Request(
        f"{upload_url}?name={parse.quote(zip_path.name)}",
        data=asset_data,
        method="POST",
        headers={
            "Authorization": f"token {pat}",
            "Content-Type": "application/zip",
            "Accept": "application/vnd.github+json",
        },
    )
    with request.urlopen(asset_req) as resp:
        asset = json.load(resp)
        return asset["browser_download_url"]

# ----------------------------------------------------------------------
# Helper: Create a zip of the whole project (excluding this script & zip)
# ----------------------------------------------------------------------
def create_zip(project_dir: Path, zip_path: Path):
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(project_dir):
            for file in files:
                fp = Path(root) / file
                # Skip this helper script and the zip we are creating
                if fp.resolve() in (zip_path.resolve(), Path(__file__).resolve()):
                    continue
                rel_path = fp.relative_to(project_dir)
                with open(fp, "rb") as f:
                    data = f.read()
                zf.writestr(str(rel_path), data)
    print(f"Created zip at {zip_path}")

# ----------------------------------------------------------------------
# Main driver
# ----------------------------------------------------------------------
def main():
    if len(sys.argv) != 3:
        print("Usage: python github_upload_and_release.py <repo_url> <PAT>")
        sys.exit(1)
    repo_url = sys.argv[1].rstrip("/")
    pat = sys.argv[2]
    # Strip trailing .git if present
    if repo_url.endswith(".git"):
        repo_url = repo_url[:-4]
    # Extract owner and repo name from the URL
    parts = repo_url.split("/")[-2:]
    owner, repo = parts[0], parts[1]

    project_dir = Path(__file__).parent.resolve()
    zip_path = project_dir / "zane_ai_full_package.zip"

    # 1️⃣ Upload every file to the repo via the Contents API
    for root, _, files in os.walk(project_dir):
        for file in files:
            fp = Path(root) / file
            # Skip this script itself and the zip (uploaded later as a release asset)
            if fp.resolve() in (Path(__file__).resolve(), zip_path.resolve()):
                continue
            rel_path = fp.relative_to(project_dir).as_posix()
            with open(fp, "rb") as f:
                content_bytes = f.read()
            print(f"Uploading {rel_path} ...")
            github_put_file(owner, repo, rel_path, content_bytes, pat)

    # 2️⃣ Create zip archive
    create_zip(project_dir, zip_path)

    # 3️⃣ Create release + upload zip as asset
    tag = f"v{int(time.time())}"
    asset_url = create_release_and_upload(owner, repo, tag, zip_path, pat)

    # 4️⃣ Print final useful values
    print(f"ZIP_PATH={zip_path}")
    print(f"REPO_URL={repo_url}")
    print(f"ASSET_URL={asset_url}")

if __name__ == "__main__":
    main()
