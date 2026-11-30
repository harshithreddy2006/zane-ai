import os, sys, zipfile
from pathlib import Path
import requests
import time

def create_zip(project_dir: Path, zip_path: Path):
    """Create a zip of the entire project directory (excluding the zip itself)."""
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(project_dir):
            for file in files:
                fp = Path(root) / file
                if fp.resolve() == zip_path.resolve():
                    continue
                rel_path = fp.relative_to(project_dir)
                zf.write(fp, rel_path)
    print(f"Created zip: {zip_path}")

def create_release_and_upload(owner: str, repo: str, tag: str, zip_path: Path, pat: str):
    """Create a GitHub release (or reuse an existing one) and upload the zip as an asset.
    Returns the browser URL of the uploaded asset.
    """
    api_base = f"https://api.github.com/repos/{owner}/{repo}"
    headers = {"Authorization": f"token {pat}", "Accept": "application/vnd.github+json"}
    # Create release
    release_data = {"tag_name": tag, "name": f"Release {tag}", "body": "Automated Zane AI release", "draft": False, "prerelease": False}
    resp = requests.post(f"{api_base}/releases", json=release_data, headers=headers)
    if resp.status_code == 201:
        release = resp.json()
    elif resp.status_code == 422:
        # Release already exists – fetch it
        releases = requests.get(f"{api_base}/releases", headers=headers).json()
        release = next((r for r in releases if r["tag_name"] == tag), None)
        if not release:
            raise RuntimeError("Release could not be created or found.")
    else:
        resp.raise_for_status()
    upload_url = release["upload_url"].split("{?")[0]
    # Upload asset
    with open(zip_path, "rb") as f:
        upload_headers = {"Authorization": f"token {pat}", "Content-Type": "application/zip"}
        params = {"name": zip_path.name}
        upload_resp = requests.post(upload_url, headers=upload_headers, params=params, data=f)
        upload_resp.raise_for_status()
        asset = upload_resp.json()
        print(f"Uploaded asset URL: {asset['browser_download_url']}")
        return asset['browser_download_url']

def main():
    if len(sys.argv) != 3:
        print("Usage: python zip_and_release.py <repo_url> <pat>")
        sys.exit(1)
    repo_url = sys.argv[1]
    pat = sys.argv[2]
    # Parse owner and repo name
    if repo_url.endswith('.git'):
        repo_url = repo_url[:-4]
    parts = repo_url.rstrip('/')
    owner, repo = parts.split('/')[-2:]
    project_dir = Path(__file__).parent.resolve()
    zip_path = project_dir / "zane_ai_full_package.zip"
    create_zip(project_dir, zip_path)
    # Use timestamp as tag to ensure uniqueness
    tag = f"v{int(time.time())}"
    asset_url = create_release_and_upload(owner, repo, tag, zip_path, pat)
    print(f"ZIP_PATH={zip_path}")
    print(f"REPO_URL={repo_url}")
    print(f"ASSET_URL={asset_url}")

if __name__ == "__main__":
    main()
