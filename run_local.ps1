# CricPulse AI - Local Development Runner (No Docker Required)
Write-Host "===============================================" -ForegroundColor Cyans
Write-Host " Starting CricPulse AI Services (Local Mode)" -ForegroundColor Green
Write-Host "===============================================" -ForegroundColor Cyan

$VENV_PYTHON = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $VENV_PYTHON)) {
    Write-Host "[!] Virtual environment not found at $VENV_PYTHON" -ForegroundColor Red
    Write-Host "[*] Creating virtualenv..." -ForegroundColor Yellow
    py -m venv .venv
    & $VENV_PYTHON -m pip install -r backend/requirements.txt -r ml-service/requirements.txt
}

Write-Host "`n1. Starting ML Service on http://localhost:8001..." -ForegroundColor Yellow
$mlProc = Start-Process -FilePath $VENV_PYTHON -ArgumentList "-m uvicorn api.main:app --port 8001 --reload" -WorkingDirectory (Join-Path $PSScriptRoot "ml-service") -PassThru -NoNewWindow

Write-Host "2. Starting Backend API Gateway on http://localhost:8000..." -ForegroundColor Yellow
$backendProc = Start-Process -FilePath $VENV_PYTHON -ArgumentList "-m uvicorn app.main:app --port 8000 --reload" -WorkingDirectory (Join-Path $PSScriptRoot "backend") -PassThru -NoNewWindow

Write-Host "3. Starting Frontend React App on http://localhost:5173..." -ForegroundColor Yellow
$frontendProc = Start-Process -FilePath "npm.cmd" -ArgumentList "run dev" -WorkingDirectory (Join-Path $PSScriptRoot "frontend") -PassThru -NoNewWindow

Write-Host "`n===============================================" -ForegroundColor Cyan
Write-Host " All services initialized successfully!" -ForegroundColor Green
Write-Host " - Frontend:   http://localhost:5173" -ForegroundColor White
Write-Host " - Backend:    http://localhost:8000/docs" -ForegroundColor White
Write-Host " - ML Service: http://localhost:8001/docs" -ForegroundColor White
Write-Host "===============================================" -ForegroundColor Cyan
