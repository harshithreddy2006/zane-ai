FROM mcr.microsoft.com/windows/servercore:ltsc2022
SHELL [\"pwsh\", \"-Command\"]
# Install PowerShell 7 (optional – many base images already have pwsh)
RUN Set-ExecutionPolicy Bypass -Scope Process -Force; \
    Invoke-WebRequest -Uri https://github.com/PowerShell/PowerShell/releases/download/v7.4.0/PowerShell-7.4.0-win-x64.msi -OutFile ps.msi; \
    Start-Process msiexec.exe -ArgumentList '/i', 'ps.msi', '/quiet', '/norestart' -NoNewWindow -Wait; \
    Remove-Item ps.msi

COPY . C:\\app
WORKDIR C:\\app
ENTRYPOINT [\"pwsh\", \"./zane_ai_deploy.ps1\"]
