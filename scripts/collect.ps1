# Local Windows runner. Keep browser temporary files out of Git.
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$runtime = Get-Content "$HOME/.cache/codex-runtimes/codex-primary-runtime/selected-framework"
$env:NODE_PATH = "$runtime/dependencies/node/node_modules"
$env:PATH = "$runtime/dependencies/node/bin;$env:PATH"
$env:PYTHONPATH = "$PWD/src"
$env:TEMP = (New-Item -Force -ItemType Directory .venv-cache).FullName
$env:TMP = $env:TEMP
$env:PYTHONIOENCODING = 'utf-8'
& .venv/Scripts/python.exe -m rf.collector
if ($LASTEXITCODE) { throw 'Fuel Finder collection failed. Check the portal, runner and rejected snapshots.' }
