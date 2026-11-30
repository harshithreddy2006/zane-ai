# Use a Windows base image that can run PowerShell scripts
FROM mcr.microsoft.com/windows/servercore:ltsc2022

# Install PowerShell 7 (if you need a newer version than the base)
SHELL [\"pwsh\", \"-Command\"]
RUN Set-ExecutionPolicy Bypass -Scope Process -Force; \
    Invoke-WebRequest -Uri https://github.com/PowerShell/PowerShell/releases/download/v7.4.0/PowerShell-7.4.0-win-x64.msi -OutFile ps.msi; \
    Start-Process msiexec.exe -ArgumentList \"/i\", \"ps.msi\", \"/quiet\", \"/norestart\" -NoNewWindow -Wait; \
    Remove-Item ps.msi

# Copy the whole repo into the container
COPY . C:\\app
WORKDIR C:\\app

# Run the deployment script when the container starts
ENTRYPOINT [\"pwsh\", \"./zane_ai_deploy.ps1\"]
