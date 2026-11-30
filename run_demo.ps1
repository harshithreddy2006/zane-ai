# run_demo.ps1
# PowerShell script to start the FastAPI server and issue a demo request.
# Adjust paths if you use a virtual environment.

# ---------------------------------------------------------------
# Install dependencies (run once)
# ---------------------------------------------------------------
# pip install -r "C:\Users\thars\.gemini\antigravity\scratch\zane_ai\requirements.txt"

# ---------------------------------------------------------------
# Start FastAPI server in background
# ---------------------------------------------------------------
Start-Process -FilePath "python" -ArgumentList "-m zane_engine.api.main" -NoNewWindow -PassThru | Out-Null

# Give the server a moment to start
Start-Sleep -Seconds 3

# ---------------------------------------------------------------
# Send a demo request
# ---------------------------------------------------------------
$payload = @{ user_input = "find_internship student_id=123 domain=AI" } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://localhost:8000/process -Body $payload -ContentType "application/json"
