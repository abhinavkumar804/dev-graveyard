@echo off
cd /d "%~dp0"
title Dev Graveyard - Fast & Reactive Server

echo ========================================================
echo   DEV GRAVEYARD: Orphaned Code & Side-Project Exchange
echo   MCA Project - COER University, Roorkee
echo ========================================================
echo.

if exist ".venv312\Scripts\python.exe" (
    echo [OK] Using virtual environment: .venv312
    echo [OK] Opening local server on http://127.0.0.1:8000
    echo Press Ctrl+C anytime to stop the server.
    echo.
    ".venv312\Scripts\python.exe" -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
) else if exist "..\.venv312\Scripts\python.exe" (
    echo [OK] Using parent virtual environment: ..\.venv312
    echo [OK] Opening local server on http://127.0.0.1:8000
    echo Press Ctrl+C anytime to stop the server.
    echo.
    "..\.venv312\Scripts\python.exe" -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
) else (
    echo [INFO] Using py launcher...
    py -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
)

pause
