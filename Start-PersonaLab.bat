@echo off
setlocal
cd /d "%~dp0" || goto fail
set "PYTHONHOME="
set "PYTHONPATH="
set "PLAYWRIGHT_BROWSERS_PATH=%CD%\.venv\browsers"
if not exist ".venv\Scripts\python.exe" goto setup
".venv\Scripts\python.exe" -c "import sys" >nul 2>&1
if not errorlevel 1 goto check
echo Repairing the local Python 3.12 environment...
py -3.12 -m venv --upgrade --without-pip .venv || goto fail
:check
".venv\Scripts\python.exe" -c "import lab.app, uvicorn, playwright.sync_api" || goto setup
if not exist "web\dist\index.html" goto setup
dir /b /ad ".venv\browsers\chromium_headless_shell-*" >nul 2>&1 && goto launch
:setup
echo Missing components. Running setup, which may require an internet connection.
call Setup-PersonaLab.bat || goto fail
:launch
".venv\Scripts\python.exe" -m lab.desktop start
if not errorlevel 1 exit /b 0
:fail
echo Startup failed. Check Python 3.12 and .lab\desktop.log or run Setup-PersonaLab.bat.
if not defined LAB_NO_OPEN pause
exit /b 1
