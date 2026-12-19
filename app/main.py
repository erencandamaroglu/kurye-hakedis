"""Kurye Hakediş — giriş noktası. baslat.bat bu dosyayı çalıştırır."""
import datetime as dt
import sys
import traceback
from pathlib import Path

UYGULAMA_KLASORU = Path(__file__).resolve().parent
sys.path.insert(0, str(UYGULAMA_KLASORU))
EXE_MI = getattr(sys, "frozen", False)
KOK = Path(sys.executable).resolve().parent if EXE_MI else UYGULAMA_KLASORU.parent
HATA_KAYDI = KOK / "veri" / "hata.log"


def hataYaz(metin):
    try:
        HATA_KAYDI.parent.mkdir(exist_ok=True)
        with open(HATA_KAYDI, "a", encoding="utf-8") as dosya:
            dosya.write(f"\n[{dt.datetime.now():%Y-%m-%d %H:%M:%S}]\n{metin}\n")
    except OSError:
        pass


def basitMesaj(metin):
    """Qt yüklenemezse Windows'un kendi mesaj kutusu."""
    try:
        import ctypes
        ctypes.windll.user32.MessageBoxW(0, metin, "Kurye Hakediş", 0x10)
    except Exception:  # noqa: BLE001
        pass


try:
    from PyQt6.QtCore import QLibraryInfo, QLocale, QTranslator
    from PyQt6.QtGui import QFont
    from PyQt6.QtWidgets import QApplication, QMessageBox
except ImportError as hataNesnesi:
    hataYaz(traceback.format_exc())
    basitMesaj("Program bileşenleri bulunamadı.\nLütfen önce kurulum.bat dosyasını çalıştırın.\n\n"
               f"Ayrıntı: {hataNesnesi}")
    sys.exit(1)

import veritabani as db  # noqa: E402
import stil  # noqa: E402


def beklenmeyenHata(tur, deger, izleme):
    metin = "".join(traceback.format_exception(tur, deger, izleme))
    hataYaz(metin)
    try:
        QMessageBox.critical(None, "Beklenmeyen hata",
                             f"Bir hata oluştu ve veri/hata.log dosyasına kaydedildi.\n\n{deger}")
    except Exception:  # noqa: BLE001
        basitMesaj(str(deger))


def main():
    sys.excepthook = beklenmeyenHata
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("KuryeHakedis.Uygulama")
    except Exception:  # noqa: BLE001
        pass

    QLocale.setDefault(QLocale(QLocale.Language.Turkish, QLocale.Country.Turkey))
    uygulama = QApplication(sys.argv)
    uygulama.setApplicationName("Kurye Hakediş")
    uygulama.setStyle("Fusion")
    uygulama.setPalette(stil.acikPalet())
    uygulama.setFont(QFont("Segoe UI", 10))
    uygulama.setStyleSheet(stil.STIL)
    uygulama.setWindowIcon(stil.simge())

    ceviri = QTranslator()
    if ceviri.load("qtbase_tr", QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)):
        uygulama.installTranslator(ceviri)

    try:
        db.baglan()
        db.gunlukYedek()
    except Exception as hataNesnesi:  # noqa: BLE001
        hataYaz(traceback.format_exc())
        QMessageBox.critical(None, "Veritabanı açılamadı",
                             f"veri/personel.db açılamadı.\n\n{hataNesnesi}\n\n"
                             "Program klasörü salt okunur bir yerde olabilir (ör. CD, korumalı klasör).")
        return 1
    if not EXE_MI:
        stil.ikonDosyasiHazirla(UYGULAMA_KLASORU / "ikon.ico")

    from anapencere import AnaPencere
    pencere = AnaPencere()
    pencere.showMaximized()
    return uygulama.exec()


if __name__ == "__main__":
    sys.exit(main())
