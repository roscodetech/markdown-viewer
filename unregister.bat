@echo off
setlocal
cd /d "%~dp0"

echo Removing Markdown Viewer file associations...

for %%E in (.md .markdown .mdown .mkd) do (
  reg delete "HKCU\Software\Classes\%%E\OpenWithProgids" /v "MarkdownViewer.File" /f >nul 2>&1
  reg delete "HKCU\Software\Classes\%%E" /ve /f >nul 2>&1
  reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\FileExts\%%E\UserChoice" /f >nul 2>&1
)

reg delete "HKCU\Software\Classes\MarkdownViewer.File" /f >nul 2>&1
reg delete "HKCU\Software\Classes\Applications\MarkdownViewer.exe" /f >nul 2>&1
reg delete "HKCU\Software\Classes\Applications\pythonw.exe\SupportedTypes" /v ".md" /f >nul 2>&1
reg delete "HKCU\Software\Classes\Applications\pythonw.exe\SupportedTypes" /v ".markdown" /f >nul 2>&1

%SystemRoot%\System32\ie4uinit.exe -ClearIconCache >nul 2>&1
%SystemRoot%\System32\ie4uinit.exe -show >nul 2>&1

echo Done. Windows will fall back to the next-best handler for .md files.
endlocal
