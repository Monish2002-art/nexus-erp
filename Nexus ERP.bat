@echo off
cd /d "%~dp0"
python main.py
if errorlevel 1 (
    echo.
    echo Nexus ERP could not start.
    pause
)
