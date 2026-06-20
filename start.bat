@echo off
title LAOS - Local Agent Operating System
cd /d "%~dp0"

where python >nul 2>&1 && goto run
where py >nul 2>&1 && goto run_py

echo Python nicht gefunden.
echo Bitte Python 3.11+ installieren: https://www.python.org/downloads/
echo.
pause
exit /b 1

:run_py
py main.py
goto end

:run
python main.py

:end
