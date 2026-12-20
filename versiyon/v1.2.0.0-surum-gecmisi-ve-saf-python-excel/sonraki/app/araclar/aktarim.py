"""Excel'e aktarma, yazdırma ve PDF."""
import datetime as dt
import os
from pathlib import Path

from PyQt6.QtCore import QMarginsF
from PyQt6.QtGui import QFont, QPageLayout, QPageSize, QTextDocument
from PyQt6.QtWidgets import QFileDialog

from araclar import xlsx
from araclar.mesaj import hata


def masaustu():
    yol = Path.home() / "Desktop"
    return yol if yol.exists() else Path.home()


def dosyaAc(yol):
    try:
        os.startfile(str(yol))
    except OSError:
        pass


def excelAktar(ebeveyn, dosyaAdi, baslik, basliklar, satirlar, paraKolonlari=()):
    """satirlar ham değerlerdir; sayılar Excel'e sayı olarak yazılır."""
    yol, _ = QFileDialog.getSaveFileName(ebeveyn, "Excel'e aktar", str(masaustu() / dosyaAdi),
                                         "Excel dosyası (*.xlsx)")
    if not yol:
        return
    tablo = [
        [(baslik, xlsx.BASLIK)],
        [(f"Oluşturma: {dt.datetime.now():%d.%m.%Y %H:%M}", xlsx.NORMAL)],
        [],
        [(ad, xlsx.SUTUN_SAG if kolon in paraKolonlari else xlsx.SUTUN) for kolon, ad in enumerate(basliklar)],
        *([(deger, xlsx.PARA if kolon in paraKolonlari else xlsx.NORMAL) for kolon, deger in enumerate(satir)]
          for satir in satirlar),
    ]
    genislikler = [min(max(len(str(satir[kolon] or "")) for satir in [basliklar, *satirlar]) + 3, 60)
                   for kolon in range(len(basliklar))]
    try:
        xlsx.yaz(yol, baslik, tablo, [max(genislik, 9) for genislik in genislikler], sabitSatir=4)
    except OSError as hataNesnesi:
        hata(ebeveyn, "Excel", f"Dosya kaydedilemedi. Dosya Excel'de açıksa kapatıp tekrar deneyin.\n\n{hataNesnesi}")
        return
    dosyaAc(yol)


def belgeYazdir(ebeveyn, html, pdfDosyaAdi=None):
    """HTML belgeyi yazdırma önizlemesinde açar; pdfDosyaAdi verilirse PDF olarak kaydeder."""
    from PyQt6.QtPrintSupport import QPrinter, QPrintPreviewDialog

    belge = QTextDocument()
    belge.setDefaultFont(QFont("Segoe UI", 9))
    belge.setHtml(html)
    yazici = QPrinter(QPrinter.PrinterMode.HighResolution)
    yazici.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
    yazici.setPageMargins(QMarginsF(12, 12, 12, 12), QPageLayout.Unit.Millimeter)
    if pdfDosyaAdi:
        yol, _ = QFileDialog.getSaveFileName(ebeveyn, "PDF olarak kaydet", str(masaustu() / pdfDosyaAdi),
                                             "PDF dosyası (*.pdf)")
        if not yol:
            return
        yazici.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
        yazici.setOutputFileName(yol)
        belge.print(yazici)
        dosyaAc(yol)
        return
    onizleme = QPrintPreviewDialog(yazici, ebeveyn)
    onizleme.setWindowTitle("Yazdır")
    onizleme.paintRequested.connect(belge.print)
    onizleme.resize(1000, 800)
    onizleme.exec()
