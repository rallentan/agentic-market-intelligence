#requires -Version 5.1
#requires -PSEdition Desktop
param([ValidateSet('Fast','Integration','Browser','All')][string]$Suite='All')
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot
$prior=$env:PYTHONPATH
$previousSuite=$env:AMI_CHECK_SUITE
Push-Location "$root/backend"
try {
    $env:PYTHONPATH="$root/backend/src"
    if ($Suite -in 'Fast','All') {
        & .venv/Scripts/ruff.exe format --check src tests
        if ($LASTEXITCODE) {throw 'Formatting failed'}
        & .venv/Scripts/ruff.exe check src tests
        if ($LASTEXITCODE) {throw 'Lint failed'}
        & .venv/Scripts/mypy.exe src
        if ($LASTEXITCODE) {throw 'Types failed'}
        node ../frontend/node_modules/prettier/bin/prettier.cjs --check ../frontend/src
        if ($LASTEXITCODE) {throw 'Frontend formatting failed'}
    }
    & "$PSScriptRoot/Npm.ps1" run build
    $targets = if ($Suite -eq 'All') {'tests'} else {"tests/test_$($Suite.ToLowerInvariant()).py"}
    $env:AMI_CHECK_SUITE=$Suite
    & .venv/Scripts/python.exe -m pytest -o "cache_dir=$root/.tools/pytest" -v --tb=short -ra $targets
    if ($LASTEXITCODE) {throw 'Verification failed'}
} finally {
    $env:AMI_CHECK_SUITE=$previousSuite
    $env:PYTHONPATH=$prior
    Pop-Location
}
