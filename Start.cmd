@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 goto python
py -3 -B app.py %*
goto end
:python
python -B app.py %*
:end
if errorlevel 1 pause
