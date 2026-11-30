import os, sys, subprocess, zipfile, pathlib, json
from pathlib import Path

def run_cmd(cmd, cwd=None, check=True):
    result = subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True)
    if check and result.returncode != 0:
        print(f'Command failed: {cmd}\nstdout:{result.stdout}\nstderr:{result.stderr}', file=sys.stderr)
        sys.exit(1)
    return result.stdout.strip()

def create_zip(project_dir: Path, zip_path: Path):
    # Create a zip of the entire project directory (excluding the zip itself if present)
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(project_dir):
            for file in files:
                fp = Path(root) / file
                # skip the zip we are creating
                if fp.resolve() == zip_path.resolve():
                    continue
                rel_path = fp.relative_to(project_dir)
                zf.write(fp, rel_path)
    print(f'Created zip: {zip_path}')

def git_init_and_push(project_dir: Path, repo_url: str, pat: str):
    # Use GitPython via subprocess
    run_cmd('git init', cwd=project_dir)
    run_cmd('git add .', cwd=project_dir)
    run_cmd('git commit -m "Initial commit – Zane AI"', cwd=project_dir)
    # embed PAT into remote URL for authentication
    if repo_url.startswith('https://'):
        auth_url = repo_url.replace('https://', f'https://{pat}@')
    else:
        auth_url = repo_url
    run_cmd(f'git remote add origin {auth_url}', cwd=project_dir)
    # push to master (or main depending on repo default). Use both to be safe.
    try:
        run_cmd('git push -u origin master', cwd=project_dir)
    except SystemExit:
        # fallback to main branch
        run_cmd('git push -u origin main', cwd=project_dir)
    print('Git push completed.')

def main():
    if len(sys.argv) != 3:
        print('Usage: python deploy_zane_ai.py <repo_url> <pat>', file=sys.stderr)
        sys.exit(1)
    repo_url = sys.argv[1]
    pat = sys.argv[2]
    project_dir = Path(__file__).parent.resolve()
    zip_path = project_dir / 'zane_ai_full_package.zip'
    create_zip(project_dir, zip_path)
    git_init_and_push(project_dir, repo_url, pat)
    # Output paths for the user
    print('ZIP_PATH=' + str(zip_path))
    print('REPO_URL=' + repo_url)

if __name__ == '__main__':
    main()
