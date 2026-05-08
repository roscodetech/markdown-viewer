@echo off
setlocal
cd /d "%~dp0"

echo.
echo === Installing Markdown Viewer dependencies ===
echo.

set "PYEXE="
where py >nul 2>&1 && set "PYEXE=py -3"
if not defined PYEXE where python >nul 2>&1 && set "PYEXE=python"
if not defined PYEXE (
  echo ERROR: Python not found on PATH. Install Python 3.10+ from https://python.org
  exit /b 1
)

echo Using: %PYEXE%
%PYEXE% -m pip install --upgrade --quiet -r requirements.txt
if errorlevel 1 (
  echo.
  echo Dependency install FAILED.
  exit /b 1
)

echo Generating icon...
%PYEXE% make_icon.py
if errorlevel 1 (
  echo WARNING: icon generation failed. The app will still work, just without a custom icon.
)

echo.
echo Done. To make this the default .md viewer, run:
echo     register.bat
echo.
endlocal
