"""GitHub'dan güncelleme: yeni sürümü denetler, indirir ve app klasörünü yeniler. veri klasörüne dokunmaz.

Tek dosyalık exe'de app klasörü ilk güncellemede oluşur; exe sonraki açılışta içindeki yerine onu çalıştırır.
"""
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import zipfile
from http.client import HTTPException
from urllib.request import Request, urlopen

import surum
from veritabani import EXE_MI, KOK

SAYFA = "https://github.com/erencandamaroglu/kurye-hakedis"
ADRES = "https://raw.githubusercontent.com/erencandamaroglu/kurye-hakedis/main/guncelleme/"
APP = KOK / "app"
GECICI = KOK / "_guncelleme"
AZAMI_BOYUT = 20 * 1024 * 1024


class GuncellemeHatasi(Exception):
    """Kullanıcıya gösterilecek hata."""


def _indir(dosyaAdi):
    istek = Request(ADRES + dosyaAdi, headers={"User-Agent": "KuryeHakedis", "Cache-Control": "no-cache"})
    try:
        with urlopen(istek, timeout=20) as yanit:
            veri = yanit.read(AZAMI_BOYUT + 1)
    except (OSError, HTTPException) as hataNesnesi:
        raise GuncellemeHatasi("GitHub'a ulaşılamadı. İnternet bağlantınızı kontrol edip tekrar deneyin.\n\n"
                               f"Ayrıntı: {hataNesnesi}") from hataNesnesi
    if len(veri) > AZAMI_BOYUT:
        raise GuncellemeHatasi("Güncelleme dosyası beklenenden büyük, indirilmedi.")
    return veri


def denetle():
    """Yeni sürüm varsa bilgisini, yoksa None döner."""
    veri = _indir("surum.json")
    try:
        bilgi = json.loads(veri)
        benimki = surum.parcala(surum.SURUM)
        yeniMi = surum.parcala(bilgi["surum"]) > benimki
        bilgi["sha256"], bilgi["paket"]  # eksik alan varsa burada anlaşılsın
        # Atlanan sürümlerin yenilikleri de görünsün
        bilgi["yenilikler"] = surum.gecmisMetni(
            [kayit for kayit in bilgi["gecmis"] if surum.parcala(kayit["surum"]) > benimki]) or "Ufak düzeltmeler."
    except (ValueError, KeyError, TypeError, AttributeError) as hataNesnesi:
        raise GuncellemeHatasi("GitHub'daki sürüm bilgisi okunamadı.") from hataNesnesi
    return bilgi if yeniMi else None


def hazirla(bilgi):
    """Yeni program dosyalarını indirir, doğrular ve geçici klasöre açar. Çalışan programa dokunmaz."""
    veri = _indir("app.zip")
    if hashlib.sha256(veri).hexdigest() != bilgi["sha256"]:
        raise GuncellemeHatasi("İndirilen dosya doğrulanamadı. Birkaç dakika sonra tekrar deneyin.")
    shutil.rmtree(GECICI, ignore_errors=True)
    try:
        with zipfile.ZipFile(io.BytesIO(veri)) as paket:
            adlar = paket.namelist()
            if "app/main.py" not in adlar or any(
                    not ad.startswith("app/") or ".." in ad.split("/") or "\\" in ad or ":" in ad for ad in adlar):
                raise GuncellemeHatasi("Güncelleme dosyasının içeriği beklenenden farklı.")
            for ad in adlar:
                if ad.endswith(".py"):
                    compile(paket.read(ad), ad, "exec")
            paket.extractall(GECICI)
    except (zipfile.BadZipFile, SyntaxError, ValueError) as hataNesnesi:
        raise GuncellemeHatasi("Güncelleme dosyası bozuk, program değiştirilmedi.") from hataNesnesi
    except OSError as hataNesnesi:
        raise GuncellemeHatasi(f"Güncelleme program klasörüne yazılamadı.\n\n{hataNesnesi}") from hataNesnesi


def uygula():
    """Hazırlanan app klasörünü eskisinin yerine koyar; olmazsa eskisini geri getirir."""
    eski = GECICI / "eski"
    try:
        eskiVar = APP.exists()
        if eskiVar:
            os.replace(APP, eski)
        try:
            os.replace(GECICI / "app", APP)
        except OSError:
            if eskiVar:
                os.replace(eski, APP)
            raise
    except OSError as hataNesnesi:
        raise GuncellemeHatasi("Program dosyaları değiştirilemedi; eski sürüm duruyor. Program klasörü başka bir "
                               f"pencerede açıksa kapatıp tekrar deneyin.\n\n{hataNesnesi}") from hataNesnesi
    shutil.rmtree(GECICI, ignore_errors=True)


def yenidenBaslat():
    """Programın yeni bir kopyasını açar; çağıran kendi penceresini kapatır."""
    if EXE_MI:
        # Bu değişken olmadan yeni exe, kapanmakta olan eskisinin geçici dosyalarını kullanmaya çalışır
        subprocess.Popen([sys.executable], env=os.environ | {"PYINSTALLER_RESET_ENVIRONMENT": "1"}, close_fds=True)
    else:
        subprocess.Popen([sys.executable, str(APP / "main.py")], cwd=KOK)
