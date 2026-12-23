@echo off
cd /d "%~dp0"
py -3 install_remote_script.py
set "install_status=%ERRORLEVEL%"
echo.
pause
exit /b %install_status%
