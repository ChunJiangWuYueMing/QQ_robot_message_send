$ErrorActionPreference = "Stop"

$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$env:PYTHONPATH = $projectRoot

Set-Location (Join-Path $projectRoot "backend")

if (Test-Path ".\.venv\Scripts\python.exe") {
  $python = ".\.venv\Scripts\python.exe"
} else {
  $python = "python"
}

& $python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
