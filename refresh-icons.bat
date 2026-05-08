@echo off
REM Force-refresh Windows Explorer icon cache.
REM Use after register.bat if .md files still show the old icon.

setlocal
echo Stopping Explorer...
taskkill /f /im explorer.exe >nul 2>&1

echo Wiping icon caches...
del /a /q "%localappdata%\IconCache.db" >nul 2>&1
del /a /f /q "%localappdata%\Microsoft\Windows\Explorer\iconcache*" >nul 2>&1
del /a /f /q "%localappdata%\Microsoft\Windows\Explorer\thumbcache*" >nul 2>&1

echo Rebuilding shell associations...
%SystemRoot%\System32\ie4uinit.exe -ClearIconCache >nul 2>&1
%SystemRoot%\System32\ie4uinit.exe -show >nul 2>&1

echo Starting Explorer...
start "" explorer.exe

echo.
echo Done. .md files should now show the new icon.
echo (Open File Explorer fresh — already-open windows may still cache.)
endlocal
