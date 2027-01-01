@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto create
".venv\Scripts\python.exe" -m pip --version >nul 2>&1 && goto install
:create
py -3.12 -m venv .venv
if errorlevel 1 python -m venv .venv
:install
if not exist ".venv\Scripts\python.exe" goto fail
set "PLAYWRIGHT_BROWSERS_PATH=%CD%\.venv\browsers"
".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto fail
".venv\Scripts\python.exe" -m playwright install --only-shell chromium || goto fail
call npm.cmd install --prefix web --ignore-scripts --no-audit --no-fund || goto fail
call npm.cmd --prefix web run build || goto fail
echo Ready. Double-click Start-PersonaLab.bat
exit /b 0
:fail
echo Setup failed. Check Python 3.12, Node 24 and network access.
if not defined LAB_NO_OPEN pause
exit /b 1
