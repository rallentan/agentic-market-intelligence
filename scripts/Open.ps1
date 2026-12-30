#requires -Version 5.1
#requires -PSEdition Desktop
param([ValidateRange(1,65535)][int]$VerifyPort)
$ErrorActionPreference='Stop'
$pin=& "$PSScriptRoot/Owner.ps1" pin
if ($pin -cnotmatch '^[A-Za-z0-9+/]{43}=$') {throw 'Invalid certificate pin'}
$chrome = @(
    "$env:ProgramFiles\Google\Chrome\Application\chrome.exe"
    "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe"
    "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe"
) | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
if (!$chrome) {throw 'Google Chrome was not found. Install Chrome to open AMI.'}
$profileName="chrome-$($pin.Substring(0,8).Replace('/','_'))"
if ($VerifyPort) { $profileName += '-check' }
$options=@("--user-data-dir=$env:LOCALAPPDATA\AMI\fixture-v1\$profileName",
    '--no-first-run','--no-default-browser-check','--disable-background-networking',
    "--ignore-certificate-errors-spki-list=$pin")
if ($VerifyPort) {
    & $chrome @options --headless --disable-gpu --dump-dom "https://127.0.0.1:$VerifyPort/" | Out-String
    if ($LASTEXITCODE) {throw 'Chrome verification failed'}
} else {
    & $chrome @options --new-window https://127.0.0.1:8443/
}
