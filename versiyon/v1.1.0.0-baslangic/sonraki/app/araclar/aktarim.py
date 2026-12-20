"""Excel'e aktarma, yazdırma ve PDF."""
import datetime as dt
import os
from pathlib import Path

from PyQt6.QtCore import QMarginsF
from PyQt6.QtGui import QFont, QPageLayout, QPageSize, QTextDocument
from PyQt6.QtWidgets import QFileDialog

from araclar.mesaj import hata


def masaustu():
    yol = Path.home() / "Desktop"
    return yol if yol.exists() else Path.home()


def dosyaAc(yol):
    try:
        os.startfile(str(yol))
    except OSError:
        pass


def excelAktar(ebeveyn, dosyaAdi, baslik, basliklar, satirlar, paraKolonlari=(), altBilgi=None):
    """satirlar ham değerlerdir; sayılar Excel'e sayı olarak yazılır."""
    yol, _ = QFileDialog.getSaveFileName(ebeveyn, "Excel'e aktar", str(masaustu() / dosyaAdi),
                                         "Excel dosyası (*.xlsx)")
    if not yol:
        return
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Font, PatternFill
        from openpyxl.utils import get_column_letter
    except ImportError:
        hata(ebeveyn, "Excel", "Excel bileşeni (openpyxl) kurulu değil. guncelle.bat dosyasını çalıştırın.")
        return

    kitap = Workbook()
    sayfa = kitap.active
    sayfa.title = "".join(harf for harf in baslik if harf not in '[]:*?/\\')[:31] or "Sayfa1"
    sayfa.append([baslik])
    sayfa["A1"].font = Font(bold=True, size=13)
    sayfa.append([f"Oluşturma: {dt.datetime.now():%d.%m.%Y %H:%M}"])
    sayfa.append([])
    sayfa.append(basliklar)
    baslikSatiri = 4
    for kolon in range(1, len(basliklar) + 1):
        hucre = sayfa.cell(row=baslikSatiri, column=kolon)
        hucre.font = Font(bold=True)
        hucre.fill = PatternFill("solid", fgColor="E9ECE6")
        hucre.alignment = Alignment(horizontal="right" if (kolon - 1) in paraKolonlari else "left")
    for satir in satirlar:
        sayfa.append(list(satir))
    for kolon in paraKolonlari:
        for satirNo in range(baslikSatiri + 1, sayfa.max_row + 1):
            sayfa.cell(row=satirNo, column=kolon + 1).number_format = '#,##0.00 "₺"'
    if altBilgi:
        sayfa.append([])
        for satir in altBilgi:
            sayfa.append(list(satir))
    for kolon in range(1, len(basliklar) + 1):
        enUzun = max((len(str(sayfa.cell(row=r, column=kolon).value or ""))
                      for r in range(baslikSatiri, sayfa.max_row + 1)), default=8)
        sayfa.column_dimensions[get_column_letter(kolon)].width = min(max(enUzun + 3, 9), 60)
    sayfa.freeze_panes = sayfa.cell(row=baslikSatiri + 1, column=1)
    try:
        kitap.save(yol)
    except PermissionError:
        hata(ebeveyn, "Excel", "Dosya kaydedilemedi. Dosya Excel'de açıksa kapatıp tekrar deneyin.")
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
