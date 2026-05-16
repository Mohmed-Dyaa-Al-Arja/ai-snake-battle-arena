@echo off
REM ============================================================
REM AI SNAKE BATTLE ARENA - MASTER LAUNCHER
REM ============================================================
REM This is the ONLY launcher file you need!
REM All functionality is consolidated here.
REM ============================================================

setlocal enabledelayedexpansion

REM Always run from this script's directory (fixes "main.py not found" when launched from other folders)
pushd "%~dp0"

REM Set console encoding to UTF-8 to prevent text display issues
chcp 65001 >nul 2>&1

REM Set window title
title AI SNAKE BATTLE ARENA - LAUNCHER

REM Clear screen
cls

REM ============================================================
REM DISPLAY WELCOME BANNER
REM ============================================================

echo.
echo ============================================================
echo.
echo          AI SNAKE BATTLE ARENA - GAME LAUNCHER
echo.
echo ============================================================
echo.

REM ============================================================
REM VERIFY PYTHON INSTALLATION
REM ============================================================

echo [*] Checking Python installation...
python --version >nul 2>&1

if errorlevel 1 (
    echo.
    echo [ERROR] Python is not installed or not in PATH!
    echo.
    echo [INFO] Please download and install Python 3.12 or later
    echo [INFO] Download from: https://www.python.org/downloads/
    echo.
    echo [IMPORTANT] During installation, check "Add Python to PATH"
    echo.
    pause
    popd
    exit /b 1
)

REM Get Python version
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [OK] Python %PYTHON_VERSION% found!
echo.

REM ============================================================
REM CHECK AND INSTALL DEPENDENCIES
REM ============================================================

echo [*] Checking required packages...
echo     - PyQt6
echo     - NumPy
echo     - SciPy
echo.

python -c "import PyQt6; import numpy; import scipy" >nul 2>&1

if errorlevel 1 (
    echo [*] Some packages are missing. Installing dependencies...
    echo.
    echo [*] This may take several minutes. Please wait...
    echo.
    
    REM Install from requirements.txt (use the same interpreter as 'python')
    python -m pip install -r requirements.txt
    
    if errorlevel 1 (
        echo.
        echo [ERROR] Failed to install dependencies!
        echo.
        echo [INFO] Possible causes:
        echo        - No internet connection
        echo        - Permission denied
        echo        - pip not found
        echo.
        echo [INFO] Try running as Administrator or manually install:
        echo        python -m pip install PyQt6 numpy scipy
        echo.
        pause
        popd
        exit /b 1
    )
)

echo [OK] All dependencies are installed!
echo.

REM ============================================================
REM VERIFY GAME FILES
REM ============================================================

echo [*] Verifying game files...

if not exist "main.py" (
    echo [ERROR] main.py not found!
    pause
    popd
    exit /b 1
)

if not exist "game.py" (
    echo [ERROR] game.py not found!
    pause
    popd
    exit /b 1
)

if not exist "gui.py" (
    echo [ERROR] gui.py not found!
    pause
    popd
    exit /b 1
)

if not exist "algorithms.py" (
    echo [ERROR] algorithms.py not found!
    pause
    popd
    exit /b 1
)

echo [OK] All game files found!
echo.

REM ============================================================
REM DISPLAY SYSTEM INFORMATION
REM ============================================================

echo [*] System Information:
echo     Python: %PYTHON_VERSION%
echo     Location: 
python -c "import sys; print('     ' + sys.executable)" 2>nul
echo.

REM ============================================================
REM START THE GAME
REM ============================================================

echo ============================================================
echo.
echo [*] Starting AI SNAKE BATTLE ARENA...
echo.
echo ============================================================
echo.

REM Run the game
python main.py

REM Check if game ran successfully
if errorlevel 1 (
    echo.
    echo ============================================================
    echo [ERROR] Game failed to start!
    echo ============================================================
    echo.
    echo Possible issues:
    echo [1] PyQt6 installation problem - try: pip install --upgrade PyQt6
    echo [2] Corrupted Python files - reinstall Python
    echo [3] Missing dependencies - run: pip install -r requirements.txt
    echo.
    pause
    popd
    exit /b 1
)

REM Game exited successfully
echo.
echo ============================================================
echo [OK] Game closed successfully!
echo ============================================================
echo.

pause
popd
exit /b 0
