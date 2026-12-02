$rootDir = $PSScriptRoot

Write-Host "====================================================" -ForegroundColor Cyan
Write-Host "  GridSense AI - Starting All Services" -ForegroundColor Cyan
Write-Host "====================================================" -ForegroundColor Cyan

Write-Host "[1/4] Launching Backend Gateway (:4000)..." -ForegroundColor Yellow
$backendDir = Join-Path $rootDir "backend"
$backendCmd = "`$host.UI.RawUI.WindowTitle = 'GridSense - Backend Gateway (:4000)'; cd '$backendDir'; npm run dev"
Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendCmd

Write-Host "[2/4] Launching Python ML Service (:8000)..." -ForegroundColor Yellow
$mlDir = Join-Path $rootDir "ml-service"
$mlCmd = "`$host.UI.RawUI.WindowTitle = 'GridSense - ML Service (:8000)'; cd '$mlDir'; py -m uvicorn app.main:app --port 8000 --host 127.0.0.1"
Start-Process powershell -ArgumentList "-NoExit", "-Command", $mlCmd

Write-Host "[3/4] Launching Python RAG Assistant Service (:8001)..." -ForegroundColor Yellow
$ragDir = Join-Path $rootDir "rag-service"
$ragCmd = "`$host.UI.RawUI.WindowTitle = 'GridSense - RAG Assistant (:8001)'; cd '$ragDir'; py -m uvicorn app.main:app --port 8001 --host 127.0.0.1"
Start-Process powershell -ArgumentList "-NoExit", "-Command", $ragCmd

Write-Host "[4/4] Launching Frontend Console (:3000)..." -ForegroundColor Yellow
$frontendDir = Join-Path $rootDir "frontend"
$frontendCmd = "`$host.UI.RawUI.WindowTitle = 'GridSense - Frontend UI (:3000)'; cd '$frontendDir'; npm run dev"
Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendCmd

Write-Host ""
Write-Host "All 4 service windows spawned successfully." -ForegroundColor Green
Write-Host "Run .\verify-all.ps1 to verify endpoints once initialization completes." -ForegroundColor Cyan
Write-Host "Run .\stop-all.ps1 to stop all services." -ForegroundColor Cyan
