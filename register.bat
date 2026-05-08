@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"

set "ROOT=%~dp0"
if "%ROOT:~-1%"=="\" set "ROOT=%ROOT:~0,-1%"

REM ---- Locate pythonw.exe (same interpreter as `py -3`) ----
set "PYW="
for /f "usebackq tokens=*" %%i in (`py -3 -c "import sys, os; p=os.path.join(os.path.dirname(sys.executable),'pythonw.exe'); print(p if os.path.exists(p) else '')" 2^>nul`) do (
  if not defined PYW if not "%%i"=="" set "PYW=%%i"
)
if not defined PYW (
  for /f "usebackq delims=" %%i in (`where pythonw 2^>nul`) do (
    if not defined PYW set "PYW=%%i"
  )
)
if not defined PYW (
  echo ERROR: pythonw.exe not found. Install Python 3.10+ first.
  exit /b 1
)

REM ---- Sanity check: verify the chosen pythonw can import pywebview ----
"%PYW%" -c "import webview" >nul 2>&1
if errorlevel 1 (
  echo ERROR: %PYW%
  echo        cannot import 'webview'. Run install.bat first.
  exit /b 1
)

set "VIEWER=%ROOT%\viewer.py"
set "ICON=%ROOT%\assets\icon.ico"

if not exist "%VIEWER%" (
  echo ERROR: viewer.py not found at "%VIEWER%"
  exit /b 1
)

REM ---- Generate the icon if it's missing ----
if not exist "%ICON%" (
  echo Generating icon...
  "%PYW%" "%ROOT%\make_icon.py" >nul 2>&1
)
if not exist "%ICON%" (
  echo WARNING: icon.ico missing — falling back to pythonw default.
  set "ICON=%PYW%,0"
)

echo Registering Markdown Viewer
echo   pythonw : %PYW%
echo   viewer  : %VIEWER%
echo   icon    : %ICON%
echo.

REM ---- ProgID: file-type definition + Explorer file icon ----
reg add "HKCU\Software\Classes\MarkdownViewer.File" /ve /d "Markdown File" /f >nul
reg add "HKCU\Software\Classes\MarkdownViewer.File" /v "FriendlyTypeName" /d "Markdown File" /f >nul
reg add "HKCU\Software\Classes\MarkdownViewer.File\DefaultIcon" /ve /d "%ICON%" /f >nul
reg add "HKCU\Software\Classes\MarkdownViewer.File\shell\open" /ve /d "Open with Markdown Viewer" /f >nul
reg add "HKCU\Software\Classes\MarkdownViewer.File\shell\open" /v "FriendlyAppName" /d "Markdown Viewer" /f >nul
reg add "HKCU\Software\Classes\MarkdownViewer.File\shell\open" /v "Icon" /d "%ICON%" /f >nul
reg add "HKCU\Software\Classes\MarkdownViewer.File\shell\open\command" /ve /d "\"%PYW%\" \"%VIEWER%\" \"%%1\"" /f >nul

REM ---- "Open with" entry under a virtual application name ----
reg add "HKCU\Software\Classes\Applications\MarkdownViewer.exe" /v "FriendlyAppName" /d "Markdown Viewer" /f >nul
reg add "HKCU\Software\Classes\Applications\MarkdownViewer.exe\DefaultIcon" /ve /d "%ICON%" /f >nul
reg add "HKCU\Software\Classes\Applications\MarkdownViewer.exe\shell\open\command" /ve /d "\"%PYW%\" \"%VIEWER%\" \"%%1\"" /f >nul
for %%E in (.md .markdown .mdown .mkd) do (
  reg add "HKCU\Software\Classes\Applications\MarkdownViewer.exe\SupportedTypes" /v "%%E" /d "" /f >nul
)

REM ---- Clean up the previous pythonw.exe-piggyback registration ----
reg delete "HKCU\Software\Classes\Applications\pythonw.exe\SupportedTypes" /v ".md" /f >nul 2>&1
reg delete "HKCU\Software\Classes\Applications\pythonw.exe\SupportedTypes" /v ".markdown" /f >nul 2>&1

REM ---- Bind extensions to the ProgID ----
for %%E in (.md .markdown .mdown .mkd) do (
  reg add "HKCU\Software\Classes\%%E" /ve /d "MarkdownViewer.File" /f >nul
  reg add "HKCU\Software\Classes\%%E\OpenWithProgids" /v "MarkdownViewer.File" /t REG_NONE /d "" /f >nul
  reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\FileExts\%%E\UserChoice" /f >nul 2>&1
)

REM ---- Refresh shell + icon cache ----
%SystemRoot%\System32\ie4uinit.exe -ClearIconCache >nul 2>&1
%SystemRoot%\System32\ie4uinit.exe -show >nul 2>&1

echo.
echo Done. Double-click any .md file to open it in Markdown Viewer.
echo If file icons in Explorer don't refresh immediately, log out/in once
echo or run:  ie4uinit.exe -ClearIconCache
echo.
endlocal
