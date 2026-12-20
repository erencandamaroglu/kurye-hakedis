"""Yayınlanacak dosyaları güncel kodla yeniler. versiyon.py gonder bunu kendisi çalıştırır.

    python paketle.py          guncelleme/ : programdaki Güncelle düğmesinin indirdiği dosyalar
    python paketle.py --tam    ayrıca KuryeHakedis.zip : ilk kez indirenler için programın tamamı

--tam her sürümde GEREKMEZ: zip'i indiren kişi Güncelle düğmesiyle son sürüme geçer. Yeniden üretilen zip'i
Windows Defender yanlışlıkla engelleyebilir ve her seferinde depo 30 MB büyür. Yalnızca python/ değişince kullanın.
"""
import hashlib
import json
import os
import runpy
import sys
import zipfile
from pathlib import Path

KOK = Path(__file__).resolve().parent
PAKET = KOK / "KuryeHakedis.zip"
GECICI = KOK / "KuryeHakedis.zip.yeni"
GUNCELLEME = KOK / "guncelleme"
ARTIK_KULLANILMAYAN = ("openpyxl", "et_xmlfile")      # eski paketten taşınmaz

appDosyalari = [KOK / "app" / "ikon.ico", KOK / "app" / "surum.json", *sorted((KOK / "app").rglob("*.py"))]


def ekle(paket, dosya, onEk=""):
    """Tarih sabittir: kod değişmediyse zip de birebir aynı çıkar, depo boşuna büyümez."""
    bilgi = zipfile.ZipInfo(onEk + dosya.relative_to(KOK).as_posix(), (2026, 1, 1, 0, 0, 0))
    bilgi.compress_type = zipfile.ZIP_DEFLATED
    paket.writestr(bilgi, dosya.read_bytes())


def tamPaket():
    """python/ klasörü eski paketten aynen alınır, program dosyaları yenilenir."""
    with zipfile.ZipFile(PAKET) as eski, zipfile.ZipFile(GECICI, "w", zipfile.ZIP_DEFLATED) as yeni:
        for bilgi in eski.infolist():
            paketAdi = bilgi.filename.partition("/site-packages/")[2].lower()
            if (bilgi.filename.startswith("KuryeHakedis/python/") and not bilgi.is_dir()
                    and not paketAdi.startswith(ARTIK_KULLANILMAYAN)):
                yeni.writestr(bilgi, eski.read(bilgi), zipfile.ZIP_DEFLATED)
        for dosya in [KOK / "baslat.bat", *appDosyalari]:
            ekle(yeni, dosya, "KuryeHakedis/")
    os.replace(GECICI, PAKET)
    print(f"{PAKET.name} yenilendi: yayından önce tarayıcıyla indirip Defender'ın engellemediğini deneyin.")


def guncellemePaketi():
    GUNCELLEME.mkdir(exist_ok=True)
    with zipfile.ZipFile(GUNCELLEME / "app.zip", "w") as appZip:
        for dosya in appDosyalari:
            ekle(appZip, dosya)
    surum = runpy.run_path(str(KOK / "app" / "surum.py"))
    (GUNCELLEME / "surum.json").write_text(json.dumps({
        "surum": surum["SURUM"],
        "paket": surum["PAKET"],
        "yenilikler": surum["gecmisMetni"](surum["GECMIS"][:1]),      # 1.1.0 sürümü bu alanı okur
        "gecmis": surum["GECMIS"],
        "sha256": hashlib.sha256((GUNCELLEME / "app.zip").read_bytes()).hexdigest(),
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Güncelleme paketi hazır: sürüm {surum['SURUM']}")


if __name__ == "__main__":
    if "--tam" in sys.argv[1:]:
        tamPaket()
    guncellemePaketi()
