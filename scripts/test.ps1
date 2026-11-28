$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$PythonExe = Join-Path $Root "apps\backend\.venv\Scripts\python.exe"
$FrontendDir = Join-Path $Root "apps\frontend"

Write-Host "=== Backend Tests (pytest) ==="
& $PythonExe -m pytest (Join-Path $Root "apps\backend\tests") -v
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "=== Backend Lint & Typecheck (ruff + mypy) ==="
& $PythonExe -m ruff check (Join-Path $Root "apps\backend")
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $PythonExe -m mypy (Join-Path $Root "apps\backend\app")
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "=== Frontend Build, Lint & Vitest ==="
& npm.cmd --prefix $FrontendDir run build
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& npm.cmd --prefix $FrontendDir run lint
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& npx.cmd --prefix $FrontendDir vitest run --root $FrontendDir --environment jsdom
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "All software checks passed!"
