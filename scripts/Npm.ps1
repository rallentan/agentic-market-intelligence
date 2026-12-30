#requires -Version 5.1
#requires -PSEdition Desktop
$ErrorActionPreference='Stop'
$tools = Join-Path $PSScriptRoot '../.tools'
$cli = Join-Path $tools 'package/bin/npm-cli.js'
if (!(Test-Path -LiteralPath $cli)) {
    New-Item -ItemType Directory -Force -Path $tools | Out-Null
    $archive = Join-Path $tools 'npm.tgz'
    Invoke-WebRequest -UseBasicParsing https://registry.npmjs.org/npm/-/npm-11.6.2.tgz -OutFile $archive
    $sha = [Security.Cryptography.SHA512]::Create()
    try {
        $hash = [Convert]::ToBase64String($sha.ComputeHash([IO.File]::ReadAllBytes($archive)))
    } finally { $sha.Dispose() }
    if ($hash -cne '7iKzNfy8lWYs3zq4oFPa8EXZz5xt9gQNKJZau3B1ErLBb6bF7sBJ00x09485DOvRT2l5Gerbl3VlZNT57MxJVA==') {throw 'Invalid npm archive'}
    tar -xzf $archive -C $tools
    if ($LASTEXITCODE) {throw 'npm extraction failed'}
}
Push-Location "$PSScriptRoot/../frontend"
try {
    node $cli @args
    if ($LASTEXITCODE) {throw 'npm command failed'}
} finally {Pop-Location}
