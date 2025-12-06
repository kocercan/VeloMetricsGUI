@echo off
REM VeloMetrics Build Script for Windows

echo ========================================
echo VeloMetrics Build Script for Windows
echo ========================================

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found! Please install Python 3.8+
    pause
    exit /b 1
)

echo Python found: 
python --version

REM Install dependencies
echo.
echo Installing dependencies...
pip uninstall -y opencv-python
pip install opencv-python-headless
pip install -r requirements-gui.txt

REM Build executable
echo.
echo Building executable...
pyinstaller --clean velometrics_win.spec

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo Build successful!
    echo ========================================
    echo Executable: dist\VeloMetrics.exe
    echo.
    echo You can now run: dist\VeloMetrics.exe
    echo.
) else (
    echo.
    echo ========================================
    echo Build failed!
    echo ========================================
    pause
    exit /b 1
)

pause
