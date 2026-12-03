@echo off
setlocal
cd /d "%~dp0"
if not exist "WCWBackstageAssault_Recompiled.exe" (
  echo ERROR: WCWBackstageAssault_Recompiled.exe not found.
  exit /b 1
)
set "MASTER=0"
set "LOG=0"
if exist diagnostics.ini (
  for /f "tokens=1,* delims=:" %%A in ('findstr /n "^" diagnostics.ini') do (
    if "%%A"=="1" set "MASTER=%%B"
    if "%%A"=="3" set "LOG=%%B"
  )
)
if "%MASTER%%LOG%"=="11" (
  "WCWBackstageAssault_Recompiled.exe" %* > boot.log 2>&1
) else (
  "WCWBackstageAssault_Recompiled.exe" %*
)
exit /b %ERRORLEVEL%
