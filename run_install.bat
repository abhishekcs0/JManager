@echo off
title JManager ODU Installer
setlocal
cd /d "%~dp0"

where python >nul 2>&1
if errorlevel 1 (
    echo [X] Python 3 was not found in PATH. Install Python 3 from https://python.org/downloads/
    pause
    exit /b 1
)

echo ========================================================
echo   JManager — 5G Cellular ODU WebUI Installer
echo   READ THE COMPATIBILITY WARNING IN README.md FIRST!
echo ========================================================
echo.
echo   1) Install over LAN Telnet (Recommended once Telnet is enabled)
echo   2) Install over USB ADB
echo   3) Build dist\jmanager.cgi only
echo.
set /p CHOICE="Enter 1, 2, or 3: "

if "%CHOICE%"=="1" (
    set /p HOST="ODU IP [192.168.225.1]: "
    if "%HOST%"=="" set HOST=192.168.225.1
    python scripts\install_telnet.py --host "%HOST%"
    pause
    exit /b %errorlevel%
)

if "%CHOICE%"=="2" (
    python scripts\install_adb.py
    pause
    exit /b %errorlevel%
)

if "%CHOICE%"=="3" (
    python scripts\build.py
    pause
    exit /b %errorlevel%
)

echo Invalid selection.
pause
exit /b 1
