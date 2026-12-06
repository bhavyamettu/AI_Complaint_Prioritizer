@echo off
title AI Complaint Prioritizer
echo =====================================================================
echo           AI COMPLAINT PRIORITIZER - REPORT. PRIORITIZE. RESOLVE.
echo =====================================================================
echo.

:: Try system python first, then Thonny's python
set PYTHON_EXEC=python
where python >nul 2>nul
if %errorlevel% neq 0 (
    if exist "%LOCALAPPDATA%\Programs\Thonny\python.exe" (
        set PYTHON_EXEC="%LOCALAPPDATA%\Programs\Thonny\python.exe"
    ) else (
        echo ERROR: Python not found! Please install Python or Thonny.
        pause
        exit /b 1
    )
)

echo Starting AI Complaint Prioritizer...
echo Open your browser and go to: http://127.0.0.1:5000
echo Press CTRL+C to stop the server.
echo.
start "" "http://127.0.0.1:5000"
%PYTHON_EXEC% app.py
pause
