#requires -Version 5.1
param([Parameter(Mandatory)][ValidateSet('init','start','web','pin','renew','drill','stage-upgrade')][string]$Command)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot
$prior=$env:PYTHONPATH
try {
    $env:PYTHONPATH="$root/backend/src"
    & "$root/backend/.venv/Scripts/python.exe" -m ami.bootstrap.main $Command
    if ($LASTEXITCODE) {throw "AMI $Command failed"}
} finally {$env:PYTHONPATH=$prior}
