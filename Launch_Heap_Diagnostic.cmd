@echo off
setlocal
cd /d "%~dp0"
if not exist "WCWBackstageAssault_Recompiled.exe" (
  echo ERROR: Game executable not found.
  pause
  exit /b 1
)
echo Capturing heap startup diagnostics for the current mods/state.toml selection...
"WCWBackstageAssault_Recompiled.exe" %* > wcw-heap-boot.log 2>&1
set "RESULT=%ERRORLEVEL%"
>>wcw-heap-boot.log echo Exit code: %RESULT%
echo Exit code: %RESULT%
echo Diagnostic report: "%~dp0wcw-heap-boot.log"
pause
exit /b %RESULT%
