@echo off
cd /d "%~dp0"
if exist "%~dp0python\pythonw.exe" goto :ac
echo Program henuz kurulmamis.
echo Once kurulum.bat dosyasini calistirin.
echo.
pause
exit /b 1

:ac
start "" "%~dp0python\pythonw.exe" "%~dp0app\main.py"
