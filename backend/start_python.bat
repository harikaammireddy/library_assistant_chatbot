@echo off
cd /d "%~dp0"
echo Library Assistant - Python Backend
echo.
echo Installing dependencies (first time only)...
pip install flask flask-cors --quiet
if errorlevel 1 (
    echo.
    echo ERROR: pip failed. Make sure Python is installed.
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo.
echo Starting backend server at http://localhost:3001
echo.
python server.py
pause
