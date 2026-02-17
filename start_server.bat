@echo off
REM GovScheme Portal - Flask Application Launcher
REM Double-click this file to start the application

echo.
echo ================================================================
echo            GovScheme Portal - Starting Server
echo ================================================================
echo.
echo [1/3] Checking Python installation...
python --version
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.x from https://www.python.org/
    pause
    exit /b 1
)

echo.
echo [2/3] Checking dependencies...
pip show Flask >nul 2>&1
if errorlevel 1 (
    echo Flask not found. Installing dependencies...
    pip install -r requirements.txt
)

echo.
echo [3/3] Starting Flask server...
echo.
echo ================================================================
echo  Application will be available at: http://localhost:5000
echo  Press Ctrl+C to stop the server
echo ================================================================
echo.

python app.py

pause
