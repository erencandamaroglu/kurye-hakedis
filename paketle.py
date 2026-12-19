"""KuryeHakedis.zip içindeki program dosyalarını güncel kodla yeniler.

    python paketle.py

Zip'teki python/ klasörü (python.org'un gömülü Python'u ve pip paketleri) aynen korunur.
"""
import os
import zipfile
from pathlib import Path

KOK = Path(__file__).resolve().parent
PAKET = KOK / "KuryeHakedis.zip"
GECICI = KOK / "KuryeHakedis.zip.yeni"

with zipfile.ZipFile(PAKET) as eski, zipfile.ZipFile(GECICI, "w", zipfile.ZIP_DEFLATED) as yeni:
    for bilgi in eski.infolist():
        if bilgi.filename.startswith("KuryeHakedis/python/") and not bilgi.is_dir():
            yeni.writestr(bilgi, eski.read(bilgi), zipfile.ZIP_DEFLATED)
    dosyalar = [KOK / "baslat.bat", KOK / "app" / "ikon.ico", *sorted((KOK / "app").rglob("*.py"))]
    for dosya in dosyalar:
        yeni.write(dosya, f"KuryeHakedis/{dosya.relative_to(KOK).as_posix()}")
os.replace(GECICI, PAKET)
print(f"{PAKET.name}: {PAKET.stat().st_size / 1024 / 1024:.1f} MB")
