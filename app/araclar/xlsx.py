"""Excel dosyası (.xlsx) yazar. Yalnızca standart kütüphane: xlsx, içinde XML olan bir zip dosyasıdır."""
import io
import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

# Hücre biçimleri: _STILLER içindeki cellXfs sırası
NORMAL, BASLIK, SUTUN, SUTUN_SAG, PARA = range(5)

_AD = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
_ILISKI = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_PAKET = "http://schemas.openxmlformats.org/package/2006"
_TUR = "application/vnd.openxmlformats-officedocument.spreadsheetml"
_XML = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
_GECERSIZ = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]")     # XML'de bulunamayan karakterler

_ICERIK_TURLERI = (
    f'{_XML}<Types xmlns="{_PAKET}/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    f'<Override PartName="/xl/workbook.xml" ContentType="{_TUR}.sheet.main+xml"/>'
    f'<Override PartName="/xl/worksheets/sheet1.xml" ContentType="{_TUR}.worksheet+xml"/>'
    f'<Override PartName="/xl/styles.xml" ContentType="{_TUR}.styles+xml"/></Types>')

_STILLER = (
    f'{_XML}<styleSheet xmlns="{_AD}">'
    '<numFmts count="1"><numFmt numFmtId="164" formatCode="#,##0.00 &quot;₺&quot;"/></numFmts>'
    '<fonts count="3"><font><sz val="11"/><name val="Calibri"/></font>'
    '<font><b/><sz val="13"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts>'
    '<fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>'
    '<fill><patternFill patternType="solid"><fgColor rgb="FFE9ECE6"/></patternFill></fill></fills>'
    '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
    '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
    '<cellXfs count="5"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
    '<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
    '<xf numFmtId="0" fontId="2" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/>'
    '<xf numFmtId="0" fontId="2" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1" applyAlignment="1">'
    '<alignment horizontal="right"/></xf>'
    '<xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/></cellXfs>'
    '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>')


def _iliskiler(*hedefler):
    satirlar = "".join(f'<Relationship Id="rId{sira}" Type="{_ILISKI}/{tur}" Target="{hedef}"/>'
                       for sira, (tur, hedef) in enumerate(hedefler, 1))
    return f'{_XML}<Relationships xmlns="{_PAKET}/relationships">{satirlar}</Relationships>'


def kolonHarfi(sira):
    """0 -> A, 25 -> Z, 26 -> AA"""
    harfler = ""
    sira += 1
    while sira:
        sira, kalan = divmod(sira - 1, 26)
        harfler = chr(65 + kalan) + harfler
    return harfler


def _hucre(adres, deger, bicim):
    if deger is None or deger == "":
        return ""
    if isinstance(deger, (int, float)):
        return f'<c r="{adres}" s="{bicim}"><v>{deger!r}</v></c>'
    # inlineStr: "=" ile başlayan metin formül sayılmaz
    metin = escape(_GECERSIZ.sub("", str(deger)))
    return f'<c r="{adres}" s="{bicim}" t="inlineStr"><is><t xml:space="preserve">{metin}</t></is></c>'


def yaz(yol, sayfaAdi, satirlar, genislikler, sabitSatir=0):
    """satirlar: her satır (değer, biçim) ikililerinin listesi. sabitSatir: kaydırınca üstte kalan satır sayısı."""
    sayfaAdi = "".join(harf for harf in _GECERSIZ.sub("", sayfaAdi) if harf not in "[]:*?/\\")[:31].strip("'") or "Sayfa1"
    kolonlar = "".join(f'<col min="{no}" max="{no}" width="{genislik}" customWidth="1"/>'
                       for no, genislik in enumerate(genislikler, 1))
    sabit = (f'<pane ySplit="{sabitSatir}" topLeftCell="A{sabitSatir + 1}" activePane="bottomLeft" state="frozen"/>'
             if sabitSatir else "")
    govde = "".join(
        f'<row r="{no}">' + "".join(_hucre(f"{kolonHarfi(k)}{no}", *hucre) for k, hucre in enumerate(satir)) + "</row>"
        for no, satir in enumerate(satirlar, 1))
    parcalar = {
        "[Content_Types].xml": _ICERIK_TURLERI,
        "_rels/.rels": _iliskiler(("officeDocument", "xl/workbook.xml")),
        "xl/workbook.xml": f'{_XML}<workbook xmlns="{_AD}" xmlns:r="{_ILISKI}"><sheets>'
                           f'<sheet name={quoteattr(sayfaAdi)} sheetId="1" r:id="rId1"/></sheets></workbook>',
        "xl/_rels/workbook.xml.rels": _iliskiler(("worksheet", "worksheets/sheet1.xml"), ("styles", "styles.xml")),
        "xl/styles.xml": _STILLER,
        "xl/worksheets/sheet1.xml":
            f'{_XML}<worksheet xmlns="{_AD}"><sheetViews><sheetView workbookViewId="0">{sabit}</sheetView></sheetViews>'
            f'<cols>{kolonlar}</cols><sheetData>{govde}</sheetData></worksheet>',
    }
    # Önce bellekte hazırlanır: yarıda hata olursa eski dosya bozulmaz
    bellek = io.BytesIO()
    with zipfile.ZipFile(bellek, "w", zipfile.ZIP_DEFLATED) as paket:
        for ad, icerik in parcalar.items():
            paket.writestr(ad, icerik.encode("utf-8"))
    Path(yol).write_bytes(bellek.getvalue())
