@echo off
REM VeloMetrics GUI Launcher for Windows

echo ========================================
echo VeloMetrics GUI
echo ========================================

REM Check if running from executable
if exist "dist\VeloMetrics.exe" (
    echo Running from executable...
    start dist\VeloMetrics.exe
    exit /b 0
)

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found!
    echo Please install Python 3.8+ or use the standalone executable
    pause
    exit /b 1
)

REM Check dependencies
python -c "import PyQt5" >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements-gui.txt
)

REM Run GUI
echo Starting VeloMetrics GUI...
python gui_app.py
