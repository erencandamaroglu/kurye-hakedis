"""KuryeHakedis.exe'nin giriş noktası: kayıtların yerini ve çalışacak program sürümünü seçer.

    KuryeHakedis.exe             programı açar
    KuryeHakedis.exe --sinama    geçici klasörde örnek veriyle bütün ekranları dener (derleme kontrolü)

Güncelle düğmesi exe'yi değiştirmez; yeni program dosyalarını kayıtların yanındaki app klasörüne koyar.
Böylece exe her sürümde yeniden indirilmez ve Windows Defender'ın karşısına hep aynı dosya çıkar.
"""
import json
import os
import sys
import tempfile
from pathlib import Path


def veriKoku(exe, ortam):
    """Exe'nin yanında kayıt varsa orası (klasörle kurulum), yoksa kullanıcının uygulama verileri klasörü."""
    yani = Path(exe).resolve().parent
    if (yani / "veri" / "personel.db").is_file():
        return yani
    return Path(ortam.get("APPDATA") or Path.home() / "AppData" / "Roaming") / "KuryeHakedis"


def surumOku(klasor):
    """(1, 3, 0, 0); program orada yoksa veya okunamıyorsa boş demet."""
    try:
        if not (klasor / "main.py").is_file():
            return ()
        return tuple(int(p) for p in json.loads((klasor / "surum.json").read_text("utf-8"))["surum"].split("."))
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return ()


def programSec(kok, gomuluSurum):
    """Güncellemeyle gelen app klasörü exe'nin içindekinden yeniyse onu, değilse None döner."""
    app = kok / "app"
    return app if surumOku(app) > gomuluSurum else None


def sinama(klasor):
    """Exe'de eksik parça var mı? Ekranlar, PDF, Excel ve yedek çalışmazsa hata verir."""
    from unittest import mock

    import main  # noqa: F401 — asıl açılışın yüklediği her şey yüklenir
    import stil
    import surum
    import veritabani as db
    from PyQt6.QtPrintSupport import QPrinter, QPrintPreviewDialog
    from PyQt6.QtWidgets import QApplication
    from anapencere import AnaPencere
    from araclar import aktarim

    uygulama = QApplication(sys.argv[:1])
    uygulama.setStyleSheet(stil.STIL)
    db.baglan()
    personelId = db.personelKaydet(None, "Sınama", "", "2026-01-01", True, "")
    db.tarifeKaydet(None, personelId, db.ILK_TARIH, 100, 5)
    db.gunKaydet(None, personelId, "2026-03-01", "calisti", 8, 10, 0, 100, "")
    pencere = AnaPencere()
    pencere.show()
    for sayfa in pencere.sayfalar:
        pencere.sekmeler.setCurrentWidget(sayfa)
        if hasattr(sayfa, "donemSecici"):
            sayfa.donemSecici.setCurrentIndex(sayfa.donemSecici.findData("tum"))
        uygulama.processEvents()
    kaydet = lambda _e, _b, yol, _f: (str(klasor / Path(yol).name), "")
    with mock.patch.object(aktarim.QFileDialog, "getSaveFileName", kaydet), \
            mock.patch.object(aktarim, "dosyaAc"), mock.patch.object(aktarim, "hata") as hata:
        for sayfa in (pencere.ozet, pencere.kayitlar, pencere.cari):
            sayfa.excelaAktar()
        pencere.cari.yazdir(pdf=True)
    QPrintPreviewDialog(QPrinter(), pencere)
    tamam = (not hata.called and len(list(klasor.glob("*.xlsx"))) == 3
             and next(klasor.glob("*.pdf")).read_bytes().startswith(b"%PDF")
             and db.yedekle("sinama").is_file() and surum.SURUM != "0.0.0.0" and not stil.simge().isNull())
    pencere.close()
    return 0 if tamam else 1


def baslat():
    if "--sinama" in sys.argv[1:]:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as gecici:
            os.environ["KURYE_KOK"] = gecici
            return sinama(Path(gecici))
    kok = veriKoku(sys.executable, os.environ)
    os.environ["KURYE_KOK"] = str(kok)
    yeniApp = programSec(kok, gomuluSurum())
    if yeniApp:
        sys.path.insert(0, str(yeniApp))
    import main
    return main.main()


def gomuluSurum():
    bilgi = json.loads((Path(sys._MEIPASS) / "surum.json").read_text("utf-8"))
    return tuple(int(p) for p in bilgi["surum"].split("."))


if __name__ == "__main__":
    sys.exit(baslat())
