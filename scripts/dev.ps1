$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$BackendDir = Join-Path $Root "apps\backend"
$FrontendDir = Join-Path $Root "apps\frontend"
$PythonExe = Join-Path $BackendDir ".venv\Scripts\python.exe"

if (-not (Test-Path $PythonExe)) {
    Write-Error "Backend venv not found at $PythonExe"
    exit 1
}

foreach ($port in @(8000, 5173)) {
    $inUse = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    if ($inUse) {
        Write-Warning "Port $port is already in use (PID: $($inUse.OwningProcess -join ', '))."
    }
}

Write-Host "Starting WiGuard AI Backend on http://127.0.0.1:8000 (Docs: http://127.0.0.1:8000/docs)"
$backendProc = Start-Process -FilePath $PythonExe `
    -ArgumentList "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000" `
    -WorkingDirectory $BackendDir `
    -PassThru

Write-Host "Starting WiGuard AI Frontend on http://127.0.0.1:5173"
$frontendProc = Start-Process -FilePath "npm.cmd" `
    -ArgumentList "--prefix", "`"$FrontendDir`"", "run", "dev" `
    -WorkingDirectory $Root `
    -PassThru

Write-Host ""
Write-Host "WiGuard AI is running:"
Write-Host "  Frontend : http://127.0.0.1:5173"
Write-Host "  Backend  : http://127.0.0.1:8000"
Write-Host "  API Docs : http://127.0.0.1:8000/docs"
Write-Host "Press Ctrl+C or close the spawned windows to stop."

try {
    Wait-Process -Id $backendProc.Id, $frontendProc.Id
} finally {
    if (-not $backendProc.HasExited) { Stop-Process -Id $backendProc.Id -Force -ErrorAction SilentlyContinue }
    if (-not $frontendProc.HasExited) { Stop-Process -Id $frontendProc.Id -Force -ErrorAction SilentlyContinue }
}
