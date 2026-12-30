@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto install
py -3.12 -m venv .venv
if errorlevel 1 python -m venv .venv
:install
if not exist ".venv\Scripts\python.exe" goto fail
set "PLAYWRIGHT_BROWSERS_PATH=%CD%\.venv\browsers"
".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto fail
".venv\Scripts\python.exe" -m playwright install --only-shell chromium || goto fail
call npm.cmd ci --prefix web --ignore-scripts --no-audit --no-fund || goto fail
call npm.cmd --prefix web run build || goto fail
echo Ready. Double-click Start-PersonaLab.bat
exit /b 0
:fail
echo Setup failed. Check Python 3.12, Node 24 and network access.
pause
exit /b 1
