"""Sayı, para ve tarih biçimlendirme (Türkçe)."""
import datetime as dt

from PyQt6.QtCore import QDate

RENK = {
    "hakedis": "#1f8a5b",
    "odenen": "#c4532f",
    "bakiye": "#2456c7",
    "uyari": "#a8741a",
    "soluk": "#7a827e",
    "yazi": "#1b1f1d",
    "toplam": "#eef1ec",
    "hesap": "#f6f7f4",
}

AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim",
         "Kasım", "Aralık"]
HAFTA = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]
HAFTA_UZUN = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]


def _trSayi(deger, ondalik=2):
    metin = f"{deger:,.{ondalik}f}"
    return metin.replace(",", "§").replace(".", ",").replace("§", ".")


def tl(deger):
    """1234.5 -> '1.234,50 ₺'"""
    deger = deger or 0.0
    if abs(deger) < 0.005:
        deger = 0.0
    return _trSayi(deger) + " ₺"


def sayi(deger):
    """7.5 -> '7,5' ; 8.0 -> '8'"""
    metin = _trSayi(deger or 0.0, 2)
    if "," in metin:
        metin = metin.rstrip("0").rstrip(",")
    return metin


def tarihTr(iso):
    """'2026-11-22' -> '22.11.2026'"""
    if not iso:
        return ""
    yil, ay, gun = iso.split("-")
    return f"{gun}.{ay}.{yil}"


def haftaGunu(iso):
    return HAFTA[dt.date.fromisoformat(iso).weekday()]


def uzunTarih(iso):
    tarih = dt.date.fromisoformat(iso)
    return f"{tarih.day} {AYLAR[tarih.month - 1]} {tarih.year}, {HAFTA_UZUN[tarih.weekday()]}"


def ayAdi(yilAy):
    yil, ay = yilAy.split("-")
    return f"{AYLAR[int(ay) - 1]} {yil}"


def bugunIso():
    return dt.date.today().isoformat()


def isoQdate(iso):
    return QDate.fromString(iso, "yyyy-MM-dd")


def bakiyeMetni(bakiye):
    if abs(bakiye) < 0.005:
        return "Hesap kapalı"
    return f"{tl(bakiye)} ödenecek" if bakiye > 0 else f"{tl(-bakiye)} fazla ödendi"


def bakiyeRengi(bakiye):
    if abs(bakiye) < 0.005:
        return RENK["soluk"]
    return RENK["bakiye"] if bakiye > 0 else RENK["odenen"]


def dosyaAdiTemizle(metin):
    cevir = str.maketrans("çğıöşüÇĞİÖŞÜ ", "cgiosuCGIOSU-")
    return "".join(harf for harf in metin.translate(cevir) if harf.isalnum() or harf in "-_.")


def htmlKacis(metin):
    return str(metin or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
