"""Yeni sürüm yayınlamak için paketleri güncel kodla yeniler.

    1. app/surum.py içinde SURUM ve YENILIKLER değiştirilir
    2. python paketle.py
    3. Değişiklikler GitHub'a gönderilir

KuryeHakedis.zip : ilk kez indirenler için programın tamamı
guncelleme/      : programdaki Güncelle düğmesinin baktığı sürüm bilgisi ve program dosyaları

Zip'teki python/ klasörü (python.org'un gömülü Python'u ve pip paketleri) aynen korunur.
"""
import hashlib
import json
import os
import runpy
import zipfile
from pathlib import Path

KOK = Path(__file__).resolve().parent
PAKET = KOK / "KuryeHakedis.zip"
GECICI = KOK / "KuryeHakedis.zip.yeni"
GUNCELLEME = KOK / "guncelleme"

appDosyalari = [KOK / "app" / "ikon.ico", *sorted((KOK / "app").rglob("*.py"))]

with zipfile.ZipFile(PAKET) as eski, zipfile.ZipFile(GECICI, "w", zipfile.ZIP_DEFLATED) as yeni:
    for bilgi in eski.infolist():
        if bilgi.filename.startswith("KuryeHakedis/python/") and not bilgi.is_dir():
            yeni.writestr(bilgi, eski.read(bilgi), zipfile.ZIP_DEFLATED)
    for dosya in [KOK / "baslat.bat", *appDosyalari]:
        yeni.write(dosya, f"KuryeHakedis/{dosya.relative_to(KOK).as_posix()}")
os.replace(GECICI, PAKET)

GUNCELLEME.mkdir(exist_ok=True)
with zipfile.ZipFile(GUNCELLEME / "app.zip", "w", zipfile.ZIP_DEFLATED) as appZip:
    for dosya in appDosyalari:
        appZip.write(dosya, dosya.relative_to(KOK).as_posix())
surum = runpy.run_path(str(KOK / "app" / "surum.py"))
(GUNCELLEME / "surum.json").write_text(json.dumps({
    "surum": surum["SURUM"],
    "paket": surum["PAKET"],
    "yenilikler": surum["YENILIKLER"],
    "sha256": hashlib.sha256((GUNCELLEME / "app.zip").read_bytes()).hexdigest(),
}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"Sürüm {surum['SURUM']}")
print(f"{PAKET.name}: {PAKET.stat().st_size / 1024 / 1024:.1f} MB")
