@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title Kurye Hakedis - Kurulum

rem ---------------------------------------------------------------
rem  Programin kendi klasorune gomulu (tasinabilir) Python kurar.
rem  Bilgisayara hicbir sey kurulmaz; klasor kopyalaninca calisir.
rem ---------------------------------------------------------------
set "PYSURUM=3.11.9"
set "PYETIKET=311"
set "KOK=%~dp0"
set "PYKLASOR=%KOK%python"
set "PYEXE=%PYKLASOR%\python.exe"
set "INDIRME=%KOK%_indirilen"

echo ==================================================
echo    Kurye Hakedis - Kurulum
echo ==================================================
echo.

if exist "%PYEXE%" goto :pythonVar

echo [1/3] Python %PYSURUM% indiriliyor...
if not exist "%INDIRME%" mkdir "%INDIRME%"
call :indir "https://www.python.org/ftp/python/%PYSURUM%/python-%PYSURUM%-embed-amd64.zip" "%INDIRME%\python.zip"
if errorlevel 1 goto :hata
echo       Arsiv aciliyor...
powershell -NoProfile -ExecutionPolicy Bypass -Command "Expand-Archive -LiteralPath '%INDIRME%\python.zip' -DestinationPath '%PYKLASOR%' -Force"
if errorlevel 1 goto :hata

rem Gomulu Python'un paketleri ve app klasorunu gormesi icin yol dosyasi
> "%PYKLASOR%\python%PYETIKET%._pth" (
  echo python%PYETIKET%.zip
  echo .
  echo ..\app
  echo import site
)
goto :pip

:pythonVar
echo [1/3] Python zaten kurulu, atlaniyor.

:pip
"%PYEXE%" -m pip --version >nul 2>&1
if not errorlevel 1 goto :pipVar
echo [2/3] pip kuruluyor...
if not exist "%INDIRME%" mkdir "%INDIRME%"
call :indir "https://bootstrap.pypa.io/get-pip.py" "%INDIRME%\get-pip.py"
if errorlevel 1 goto :hata
"%PYEXE%" "%INDIRME%\get-pip.py" --no-warn-script-location --disable-pip-version-check
if errorlevel 1 goto :hata
goto :paketler

:pipVar
echo [2/3] pip zaten kurulu, atlaniyor.

:paketler
echo [3/3] Gerekli paketler kuruluyor, birkac dakika surebilir...
"%PYEXE%" -m pip install --no-warn-script-location --disable-pip-version-check -r "%KOK%requirements.txt"
if errorlevel 1 goto :hata

if exist "%INDIRME%" rmdir /s /q "%INDIRME%"
if not exist "%KOK%veri" mkdir "%KOK%veri"

echo.
echo ==================================================
echo    Kurulum tamamlandi.
echo    Programi acmak icin: baslat.bat
echo    Bu klasoru oldugu gibi baska bir bilgisayara
echo    kopyalayabilirsiniz, tekrar kurulum gerekmez.
echo ==================================================
echo.
pause
exit /b 0

rem ---------------------------------------------------------------
:indir
rem  %1 = adres, %2 = hedef dosya. Once curl, olmazsa PowerShell.
where curl >nul 2>&1
if errorlevel 1 goto :indirPowershell
curl -L --fail --retry 3 --progress-bar -o "%~2" "%~1"
if not errorlevel 1 exit /b 0
:indirPowershell
powershell -NoProfile -ExecutionPolicy Bypass -Command "[Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; $ProgressPreference='SilentlyContinue'; Invoke-WebRequest -UseBasicParsing -Uri '%~1' -OutFile '%~2'"
exit /b %errorlevel%

:hata
echo.
echo HATA: Kurulum tamamlanamadi.
echo Internet baglantinizi kontrol edip kurulum.bat dosyasini tekrar calistirin.
echo.
pause
exit /b 1
