@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title Kurye Hakedis - Guncelleme

rem ---------------------------------------------------------------
rem  1) Veritabanini yedekler
rem  2) Klasorde guncelleme.zip varsa icindeki app klasorunu yeniler
rem     (veri klasorune dokunulmaz)
rem  3) Python paketlerini gunceller
rem ---------------------------------------------------------------
set "KOK=%~dp0"
set "PYEXE=%KOK%python\python.exe"

if exist "%PYEXE%" goto :basla
echo Program kurulu degil, once kurulum yapiliyor...
call "%KOK%kurulum.bat"
exit /b

:basla
echo ==================================================
echo    Kurye Hakedis - Guncelleme
echo ==================================================
echo.
echo Program aciksa once kapatin.
echo.

echo [1/3] Veriler yedekleniyor...
"%PYEXE%" "%KOK%app\bakim.py" yedekle
if errorlevel 1 goto :hata

echo [2/3] Guncelleme paketi kontrol ediliyor...
if not exist "%KOK%guncelleme.zip" goto :zipYok
set "GECICI=%KOK%_guncelleme"
if exist "%GECICI%" rmdir /s /q "%GECICI%"
powershell -NoProfile -ExecutionPolicy Bypass -Command "Expand-Archive -LiteralPath '%KOK%guncelleme.zip' -DestinationPath '%GECICI%' -Force"
if errorlevel 1 goto :hata
set "YENIAPP="
for /d /r "%GECICI%" %%K in (app) do if not defined YENIAPP if exist "%%K\main.py" set "YENIAPP=%%K"
if not defined YENIAPP goto :zipGecersiz
robocopy "%YENIAPP%" "%KOK%app" /E /NFL /NDL /NJH /NJS /NP >nul
if errorlevel 8 goto :hata
if exist "%YENIAPP%\..\requirements.txt" copy /y "%YENIAPP%\..\requirements.txt" "%KOK%requirements.txt" >nul
rmdir /s /q "%GECICI%"
del /q "%KOK%guncelleme.zip"
echo       Program dosyalari guncellendi.
goto :paketler

:zipGecersiz
rmdir /s /q "%GECICI%"
echo       guncelleme.zip icinde app klasoru bulunamadi, atlandi.
goto :paketler

:zipYok
echo       guncelleme.zip yok, program dosyalari ayni kaldi.

:paketler
echo [3/3] Paketler guncelleniyor...
"%PYEXE%" -m pip install --upgrade --no-warn-script-location --disable-pip-version-check pip
"%PYEXE%" -m pip install --upgrade --no-warn-script-location --disable-pip-version-check -r "%KOK%requirements.txt"
if errorlevel 1 goto :hata

echo.
echo Guncelleme tamamlandi. Programi baslat.bat ile acabilirsiniz.
echo.
pause
exit /b 0

:hata
echo.
echo HATA: Guncelleme tamamlanamadi. Verileriniz yedeklendi: veri\yedek
echo.
pause
exit /b 1
