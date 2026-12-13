@echo off
setlocal
"%~dp0runtime\python.exe" -B "%~dp0app\app.py" %*
set "run_status=%ERRORLEVEL%"
if not "%run_status%"=="0" pause
exit /b %run_status%
