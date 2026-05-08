@echo off
setlocal
cd /d "%~dp0"

echo === Markdown Viewer — debug runner =================================
echo.
echo This runs viewer.py with python.exe so you can SEE the console.
echo Any error / traceback will print below. Close this window when done.
echo.

set "PY="
where py >nul 2>&1 && set "PY=py -3"
if not defined PY where python >nul 2>&1 && set "PY=python"
if not defined PY (
  echo ERROR: Python is not on PATH.
  pause & exit /b 1
)
echo Using: %PY%
echo.

echo --- Probing required imports ----------------------------------------
%PY% -c "import sys; print('python:', sys.executable); print('version:', sys.version)"
%PY% -c "import webview, sys; print('pywebview:', webview.__version__ if hasattr(webview,'__version__') else 'OK', 'at', getattr(webview,'__file__','?'))" 2>&1
%PY% -c "import markdown_it; print('markdown-it-py: OK')" 2>&1
%PY% -c "import mdit_py_plugins; print('mdit-py-plugins: OK')" 2>&1
%PY% -c "import linkify_it; print('linkify-it-py: OK')" 2>&1
%PY% -c "import pygments; print('pygments:', pygments.__version__)" 2>&1
echo.

set "TARGET=%~1"
if "%TARGET%"=="" set "TARGET=%~dp0sample.md"
echo --- Launching viewer on: %TARGET% ----------------------------------
echo.
%PY% "%~dp0viewer.py" "%TARGET%"
set "RC=%ERRORLEVEL%"
echo.
echo --- viewer exited with code %RC% ----
echo.
echo Crash log (if any): %TEMP%\markdown-viewer.log
if exist "%TEMP%\markdown-viewer.log" (
  echo.
  echo --- last 40 lines of log ---
  powershell -NoProfile -Command "Get-Content -Tail 40 -Path '%TEMP%\markdown-viewer.log'"
)
echo.
pause
endlocal
