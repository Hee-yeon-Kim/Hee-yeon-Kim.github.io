@echo off
setlocal
cd /d "%~dp0"
set "SITE_PYTHON=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if not exist "%SITE_PYTHON%" set "SITE_PYTHON=python"

echo Building website from data files...
"%SITE_PYTHON%" -X utf8 scripts\build.py
if errorlevel 1 goto failed

echo Generating CV...
"%SITE_PYTHON%" -X utf8 scripts\generate_cv.py
if errorlevel 1 goto failed

echo Checking pages and local links...
"%SITE_PYTHON%" -X utf8 scripts\check_site.py
if errorlevel 1 goto failed

echo.
echo Done. Refresh the local preview or open index.html and Heeyeon_Kim_CV.pdf.
echo This command only updates local files. Nothing is pushed or deployed.
if /i not "%~1"=="--no-pause" pause
exit /b 0

:failed
echo.
echo Update failed. Review the error above and check the JSON file syntax.
echo Nothing has been pushed or deployed.
if /i not "%~1"=="--no-pause" pause
exit /b 1
