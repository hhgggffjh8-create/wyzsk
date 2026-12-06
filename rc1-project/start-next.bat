@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (python serve-app.py --open) else (py -3 serve-app.py --open)
pause
