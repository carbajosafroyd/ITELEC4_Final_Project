$ErrorActionPreference = "Stop"

$PyDir = Join-Path $PSScriptRoot "python_ai"
$VenvDir = Join-Path $PyDir ".venv"
$VenvPython = Join-Path $VenvDir "Scripts\python.exe"

Write-Host "=== SiklabSafe AI Automated Setup ===" -ForegroundColor Cyan
python --version

if (-not (Test-Path $VenvPython)) {
    Write-Host "Creating Python virtual environment at $VenvDir ..."
    python -m venv $VenvDir
}

Write-Host "Upgrading pip and installing dependencies..."
& $VenvPython -m pip install --upgrade pip
& $VenvPython -m pip install -r (Join-Path $PyDir "requirements.txt")

Write-Host "Training RandomForestClassifier on synthetic dataset..."
& $VenvPython (Join-Path $PyDir "train_model.py")

Write-Host "`nSetup complete! Next step: run .\run_demo.ps1" -ForegroundColor Green
