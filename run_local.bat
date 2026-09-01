@echo off
echo ===============================================
echo  Starting CricPulse AI Services (Local Mode)
echo ===============================================

SET VENV_PYTHON=%~dp0.venv\Scripts\python.exe

IF NOT EXIST "%VENV_PYTHON%" (
    echo Virtual environment not found. Creating .venv...
    py -m venv .venv
    "%VENV_PYTHON%" -m pip install -r backend/requirements.txt -r ml-service/requirements.txt
)

echo Starting ML Service on http://localhost:8001...
start "CricPulse ML Service" cmd /k "cd /d "%~dp0ml-service" && "%VENV_PYTHON%" -m uvicorn api.main:app --port 8001 --reload"

echo Starting Backend API Gateway on http://localhost:8000...
start "CricPulse Backend API" cmd /k "cd /d "%~dp0backend" && "%VENV_PYTHON%" -m uvicorn app.main:app --port 8000 --reload"

echo Starting Frontend React App on http://localhost:5173...
start "CricPulse Frontend" cmd /k "cd /d "%~dp0frontend" && npm run dev"

echo ===============================================
echo  All services launched in separate windows!
echo  - Frontend:   http://localhost:5173
echo  - Backend:    http://localhost:8000/docs
echo  - ML Service: http://localhost:8001/docs
echo ===============================================
