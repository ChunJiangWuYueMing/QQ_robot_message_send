$ErrorActionPreference = "Stop"

Set-Location (Join-Path $PSScriptRoot "..\frontend")

if (Test-Path ".\node_modules\.bin\vite.cmd") {
  & ".\node_modules\.bin\vite.cmd" --host 0.0.0.0 --port 5173
} else {
  npm run dev
}
