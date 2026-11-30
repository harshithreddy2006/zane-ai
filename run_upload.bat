@echo off
rem ------------------------------------------------------------
rem One‑click helper to run the GitHub upload script
rem ------------------------------------------------------------

rem Clear proxy env vars (direct connection). Comment out the next two lines if you need to go through your corporate proxy.
set "http_proxy="
set "https_proxy="

rem Activate the virtual environment
call ".venv\Scripts\activate.bat"

rem Run the upload script – replace the PAT placeholder if you prefer to keep it secret
python github_upload_and_release.py https://github.com/harshithreddy2006/zane-ai.git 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

rem Pause so you can see the output before the window closes
pause
