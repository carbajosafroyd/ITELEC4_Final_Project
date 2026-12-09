param(
    [ValidateSet("http", "mqtt", "serial-file")]
    [string]$Mode = "http"
)

$ErrorActionPreference = "Stop"
$PyDir = Join-Path $PSScriptRoot "python_ai"
$VenvPython = Join-Path $PyDir ".venv\Scripts\python.exe"

if (-not (Test-Path $VenvPython)) {
    Write-Host "Virtual environment not found. Running setup.ps1 first..." -ForegroundColor Yellow
    & (Join-Path $PSScriptRoot "setup.ps1")
}

# Stop any previous SiklabSafe worker, HTTP bridge, or Streamlit instances
Get-CimInstance Win32_Process -Filter "Name LIKE 'python%'" |
    Where-Object { $_.CommandLine -match "worker\.py|http_bridge\.py|streamlit" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }

Write-Host "Starting SiklabSafe AI Bridge ($Mode mode)..." -ForegroundColor Cyan
if ($Mode -eq "http") {
    $WorkerProc = Start-Process -FilePath $VenvPython -ArgumentList "-u", "http_bridge.py", "--port", "8000" -WorkingDirectory $PyDir -PassThru
} else {
    $WorkerProc = Start-Process -FilePath $VenvPython -ArgumentList "-u", "worker.py", "--mode", $Mode -WorkingDirectory $PyDir -PassThru
}

Write-Host "Starting Streamlit Dashboard at http://localhost:8501 ..." -ForegroundColor Green
Set-Location $PyDir
try {
    & $VenvPython -m streamlit run app.py
} finally {
    if ($WorkerProc -and -not $WorkerProc.HasExited) {
        Stop-Process -Id $WorkerProc.Id -Force -ErrorAction SilentlyContinue
    }
}
