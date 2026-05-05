param(
  [Parameter(Mandatory = $true)]
  [string]$Recipient,

  [Parameter(Mandatory = $true)]
  [string]$Message,

  [string]$Attachment = ""
)

$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

if (Test-Path ".\.venv\Scripts\python.exe") {
  $python = ".\.venv\Scripts\python.exe"
} else {
  $python = "python"
}

$args = @("-m", "automation.scripts.qq_adapter_runtime", "send", "--recipient", $Recipient, "--message", $Message)
if ($Attachment) {
  $args += @("--attachment", $Attachment)
}

& $python @args
