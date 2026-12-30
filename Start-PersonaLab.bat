@echo off
setlocal
cd /d "%~dp0"
set "PLAYWRIGHT_BROWSERS_PATH=%CD%\.venv\browsers"
if not exist ".venv\Scripts\python.exe" goto fail
".venv\Scripts\python.exe" -m lab.desktop start
if not errorlevel 1 exit /b 0
:fail
echo See the error above. For missing dependencies run Setup-PersonaLab.bat first.
if not defined LAB_NO_OPEN pause
exit /b 1
