"""Cari: personel bazında hakediş / ödeme hareketleri, yürüyen bakiye, ekstre yazdırma."""
import datetime as dt

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QCheckBox, QGridLayout, QHBoxLayout, QLabel, QSplitter, QVBoxLayout, QWidget

import veritabani as db
from araclar.aktarim import belgeYazdir, excelAktar
from araclar.bicim import (RENK, bakiyeMetni, bakiyeRengi, dosyaAdiTemizle, htmlKacis, sayi, tarihTr, tl)
from araclar.bilesen import DonemSecici, Kart
from araclar.mesaj import bilgi
from araclar.tablo import H, S, Tablo
from diyaloglar.gun import GunDiyalog
from diyaloglar.hareket import HareketDiyalog
from sayfalar.temel import TemelSayfa

EKSTRE_BASLIKLARI = ["Tarih", "Açıklama", "Hakediş", "Ödenen", "Bakiye"]


def gunAciklamasi(gun):
    parcalar = []
    if gun["durum"] != "calisti":
        parcalar.append(db.DURUMLAR.get(gun["durum"], gun["durum"]))
    if gun["saat"]:
        parcalar.append(f"{sayi(gun['saat'])} sa × {tl(gun['saatlik'])}")
    if gun["km"]:
        parcalar.append(f"{sayi(gun['km'])} km × {tl(gun['kmUcret'])}")
    if gun["ek"]:
        parcalar.append(f"ek {tl(gun['ek'])}")
    metin = "Mesai: " + " + ".join(parcalar) if parcalar else "Günlük kayıt"
    if gun["odenen"]:
        metin += " · o gün ödeme"
    if gun["notlar"]:
        metin += f" — {gun['notlar']}"
    return metin


class CariSayfasi(TemelSayfa):
    baslik = "Cari"

    def __init__(self, anaPencere):
        super().__init__(anaPencere)
        self.seciliPersonelId = None
        self.ekstreSatirlari = []        # (tarih, açıklama, hakediş, ödenen, bakiye) — yazdırma / Excel için
        self.ozetBilgisi = {}

        self.ustSatir.addStretch()
        self.ustSatir.addWidget(QLabel("Dönem:"))
        self.donemSecici = DonemSecici()
        self.donemSecici.currentIndexChanged.connect(self.ekstreDoldur)
        self.ustSatir.addWidget(self.donemSecici)

        bolucu = QSplitter(Qt.Orientation.Horizontal)
        bolucu.setChildrenCollapsible(False)

        # --- sol: personel listesi
        sol = QWidget()
        solDuzen = QVBoxLayout(sol)
        solDuzen.setContentsMargins(0, 0, 0, 0)
        self.pasifKutusu = QCheckBox("Pasif personeli de göster")
        self.pasifKutusu.toggled.connect(self.listeDoldur)
        solDuzen.addWidget(self.pasifKutusu)
        self.personelListesi = Tablo(["Personel", "Güncel bakiye"], sagKolonlar=(1,), uzayanKolon=0)
        self.personelListesi.itemSelectionChanged.connect(self.personelSecildi)
        solDuzen.addWidget(self.personelListesi, 1)
        bolucu.addWidget(sol)

        # --- sağ: ekstre
        sag = QWidget()
        sagDuzen = QVBoxLayout(sag)
        sagDuzen.setContentsMargins(6, 0, 0, 0)
        sagDuzen.setSpacing(10)
        self.adEtiketi = QLabel("Personel seçin")
        self.adEtiketi.setObjectName("altBaslik")
        sagDuzen.addWidget(self.adEtiketi)

        kartlar = QGridLayout()
        kartlar.setSpacing(10)
        self.devirKarti = Kart("Devreden bakiye", RENK["yazi"])
        self.hakedisKarti = Kart("Dönem hakedişi", RENK["hakedis"])
        self.odenenKarti = Kart("Dönemde ödenen", RENK["odenen"])
        self.bakiyeKarti = Kart("Dönem sonu bakiye", RENK["bakiye"])
        for sira, kart in enumerate((self.devirKarti, self.hakedisKarti, self.odenenKarti, self.bakiyeKarti)):
            kartlar.addWidget(kart, 0, sira)
        sagDuzen.addLayout(kartlar)

        butonlar = QHBoxLayout()
        butonlar.addWidget(self.buton("+ Ödeme yap", self.odemeYap, birincil=True,
                                      ipucu="Tutar olarak güncel bakiye önerilir"))
        butonlar.addWidget(self.buton("+ Avans / Prim / Kesinti", self.hareketEkle))
        butonlar.addWidget(self.buton("+ Günlük kayıt", self.gunEkle))
        butonlar.addStretch()
        butonlar.addWidget(self.buton("Yazdır", self.yazdir))
        butonlar.addWidget(self.buton("PDF", lambda: self.yazdir(pdf=True)))
        butonlar.addWidget(self.buton("Excel", self.excelaAktar))
        sagDuzen.addLayout(butonlar)

        self.ekstreTablosu = Tablo(EKSTRE_BASLIKLARI, sagKolonlar=(2, 3, 4), uzayanKolon=1)
        self.ekstreTablosu.cellDoubleClicked.connect(lambda *_: self.kayitDuzenle())
        sagDuzen.addWidget(self.ekstreTablosu, 1)
        sagDuzen.addWidget(self.ipucuEtiketi(
            "Çift tıklayınca kayıt düzenlenir. Bakiye + ise personele ödenecek tutar, − ise fazla ödeme / avanstır."))
        bolucu.addWidget(sag)
        bolucu.setSizes([280, 900])
        self.duzen.addWidget(bolucu, 1)

    # ------------------------------------------------------------ yükleme
    def yenile(self):
        self.donemSecici.yenile()
        self.listeDoldur()

    def personelGoster(self, personelId):
        personel = db.personelAl(personelId)
        if personel and not personel["aktif"]:
            self.pasifKutusu.setChecked(True)
        self.seciliPersonelId = personelId
        self.yenile()

    def listeDoldur(self):
        bakiyeler = db.bakiyeler()
        satirlar = []
        for personel in db.personeller():
            bakiye = bakiyeler.get(personel["id"], 0.0)
            if not personel["aktif"] and not self.pasifKutusu.isChecked() and personel["id"] != self.seciliPersonelId:
                continue
            ad = personel["ad"] + ("" if personel["aktif"] else "  (pasif)")
            satirlar.append(S([H(ad, None if personel["aktif"] else RENK["soluk"]),
                               H(tl(bakiye), bakiyeRengi(bakiye), kalin=True)], veri=personel["id"]))
        self.personelListesi.blockSignals(True)
        self.personelListesi.doldur(satirlar)
        bulundu = self.seciliPersonelId and self.personelListesi.veriSec(self.seciliPersonelId)
        if not bulundu and satirlar:
            self.personelListesi.selectRow(0)
            self.seciliPersonelId = self.personelListesi.seciliVeri()
        elif not satirlar:
            self.seciliPersonelId = None
        self.personelListesi.blockSignals(False)
        self.ekstreDoldur()

    def personelSecildi(self):
        personelId = self.personelListesi.seciliVeri()
        if personelId and personelId != self.seciliPersonelId:
            self.seciliPersonelId = personelId
            self.ekstreDoldur()

    def ekstreDoldur(self):
        personelId = self.seciliPersonelId
        if not personelId:
            self.adEtiketi.setText("Henüz personel yok — Personel sekmesinden ekleyin.")
            self.ekstreTablosu.doldur([])
            self.ekstreSatirlari = []
            return
        personel = db.personelAl(personelId)
        guncelBakiye = db.bakiye(personelId)
        telefon = f" · {personel['telefon']}" if personel["telefon"] else ""
        self.adEtiketi.setText(
            f"{htmlKacis(personel['ad'])}<span style='font-size:10pt;font-weight:400;color:{RENK['soluk']}'>"
            f"{htmlKacis(telefon)} · Güncel durum: </span>"
            f"<span style='font-size:11pt;color:{bakiyeRengi(guncelBakiye)}'>{bakiyeMetni(guncelBakiye)}</span>")

        baslangic, bitis = self.donemSecici.aralik()
        devreden = db.bakiye(personelId, oncesi=baslangic) if baslangic else 0.0
        aralikKosulu = "AND tarih BETWEEN ? AND ?" if baslangic else ""
        parametreler = (personelId, baslangic, bitis) if baslangic else (personelId,)
        gunler = db.sorgu(f"SELECT * FROM vGun WHERE personelId=? {aralikKosulu}", parametreler)
        hareketler = db.sorgu(f"SELECT * FROM hareketler WHERE personelId=? {aralikKosulu}", parametreler)

        olaylar = [(g["tarih"], 0, g["id"], "gun", g) for g in gunler]
        olaylar += [(h["tarih"], 1, h["id"], "hareket", h) for h in hareketler]
        olaylar.sort(key=lambda olay: olay[:3])

        satirlar, self.ekstreSatirlari = [], []
        bakiye = devreden
        toplamHakedis = toplamOdenen = 0.0
        if baslangic:
            satirlar.append(S(["", "Devreden bakiye", "", "", H(tl(devreden), bakiyeRengi(devreden))],
                              kalin=True, arkaPlan=RENK["toplam"]))
            self.ekstreSatirlari.append(("", "Devreden bakiye", None, None, devreden))
        for tarih, _sira, kayitId, kaynak, kayit in olaylar:
            if kaynak == "gun":
                alacak, borc = kayit["hakedis"], kayit["odenen"]
                aciklama = gunAciklamasi(kayit)
            else:
                alacak, borc = db.hareketEtki(kayit["tur"], kayit["tutar"])
                aciklama = db.TURLER.get(kayit["tur"], kayit["tur"])
                if kayit["aciklama"]:
                    aciklama += f" — {kayit['aciklama']}"
            bakiye += alacak - borc
            toplamHakedis += alacak
            toplamOdenen += borc
            satirlar.append(S([
                tarihTr(tarih), H(aciklama, None if kaynak == "gun" else RENK["yazi"], kalin=kaynak == "hareket"),
                H(tl(alacak) if alacak else "", RENK["hakedis"]), H(tl(borc) if borc else "", RENK["odenen"]),
                H(tl(bakiye), bakiyeRengi(bakiye))], veri=f"{kaynak}:{kayitId}"))
            self.ekstreSatirlari.append((tarihTr(tarih), aciklama, alacak or None, borc or None, bakiye))
        satirlar.append(S(["", "DÖNEM TOPLAMI", tl(toplamHakedis), tl(toplamOdenen), tl(bakiye)],
                          kalin=True, arkaPlan=RENK["toplam"]))
        self.ekstreTablosu.doldur(satirlar)
        self.ekstreTablosu.scrollToBottom()

        self.devirKarti.ayarla(tl(devreden), "dönem başındaki bakiye" if baslangic else "tüm zamanlar seçili")
        self.hakedisKarti.ayarla(tl(toplamHakedis), f"{sum(1 for g in gunler if g['durum'] == 'calisti')} iş günü")
        self.odenenKarti.ayarla(tl(toplamOdenen), "")
        self.bakiyeKarti.ayarla(tl(bakiye), bakiyeMetni(bakiye), bakiyeRengi(bakiye))
        self.ozetBilgisi = dict(ad=personel["ad"], devreden=devreden, hakedis=toplamHakedis, odenen=toplamOdenen,
                                bakiye=bakiye, guncel=guncelBakiye)

    # ------------------------------------------------------------ işlemler
    def personelGerekli(self):
        if not self.seciliPersonelId:
            bilgi(self, "Personel seçin", "Önce soldaki listeden bir personel seçin.")
            return False
        return True

    def odemeYap(self):
        if not self.personelGerekli():
            return
        bakiye = db.bakiye(self.seciliPersonelId)
        if HareketDiyalog(self, personelId=self.seciliPersonelId, tur="odeme", tutar=max(bakiye, 0.0)).exec():
            self.yenile()

    def hareketEkle(self):
        if self.personelGerekli() and HareketDiyalog(self, personelId=self.seciliPersonelId, tur="avans").exec():
            self.yenile()

    def gunEkle(self):
        if self.personelGerekli() and GunDiyalog(self, personelId=self.seciliPersonelId).exec():
            self.yenile()

    def kayitDuzenle(self):
        veri = self.ekstreTablosu.seciliVeri()
        if not veri:
            return
        kaynak, kayitId = veri.split(":")
        diyalog = GunDiyalog(self, gunId=int(kayitId)) if kaynak == "gun" else HareketDiyalog(self, hareketId=int(kayitId))
        if diyalog.exec():
            self.yenile()

    def excelaAktar(self):
        if not self.personelGerekli():
            return
        ad = self.ozetBilgisi["ad"]
        excelAktar(self, f"cari-{dosyaAdiTemizle(ad)}-{self.donemSecici.donem()}.xlsx",
                   f"Cari Ekstre - {ad} - {self.donemSecici.currentText()}", EKSTRE_BASLIKLARI,
                   self.ekstreSatirlari, paraKolonlari=(2, 3, 4))

    def yazdir(self, pdf=False):
        if not self.personelGerekli():
            return
        ad = self.ozetBilgisi["ad"]
        pdfAdi = f"cari-{dosyaAdiTemizle(ad)}-{self.donemSecici.donem()}.pdf" if pdf else None
        belgeYazdir(self, self.ekstreHtml(), pdfAdi)

    def ekstreHtml(self):
        firma = db.ayarAl("firmaAdi", "")
        ozet = self.ozetBilgisi
        satirHtml = []
        for tarih, aciklama, alacak, borc, bakiye in self.ekstreSatirlari:
            satirHtml.append(
                f"<tr><td>{tarih}</td><td>{htmlKacis(aciklama)}</td>"
                f"<td align='right'>{tl(alacak) if alacak else ''}</td>"
                f"<td align='right'>{tl(borc) if borc else ''}</td>"
                f"<td align='right'>{tl(bakiye)}</td></tr>")
        return f"""
        <html><body style="font-family:'Segoe UI'; font-size:9pt">
        <table width="100%"><tr>
          <td><span style="font-size:14pt"><b>{htmlKacis(firma) or 'Kurye Hakediş'}</b></span><br>
              <span style="font-size:12pt">Cari Hesap Ekstresi</span></td>
          <td align="right">Düzenleme: {dt.date.today():%d.%m.%Y}<br>Dönem: {htmlKacis(self.donemSecici.currentText())}</td>
        </tr></table>
        <p style="font-size:11pt"><b>{htmlKacis(ozet['ad'])}</b></p>
        <table width="100%" cellspacing="0" cellpadding="4" border="1" style="border-color:#999">
          <tr style="background:#e9ece6"><th align="left">Tarih</th><th align="left">Açıklama</th>
              <th align="right">Hakediş</th><th align="right">Ödenen</th><th align="right">Bakiye</th></tr>
          {''.join(satirHtml)}
          <tr style="background:#e9ece6"><td></td><td><b>DÖNEM TOPLAMI</b></td>
              <td align="right"><b>{tl(ozet['hakedis'])}</b></td><td align="right"><b>{tl(ozet['odenen'])}</b></td>
              <td align="right"><b>{tl(ozet['bakiye'])}</b></td></tr>
        </table>
        <p>Devreden {tl(ozet['devreden'])} + Hakediş {tl(ozet['hakedis'])} − Ödenen {tl(ozet['odenen'])}
           = <b>{tl(ozet['bakiye'])}</b> ({bakiyeMetni(ozet['bakiye'])})</p>
        <br><br>
        <table width="100%"><tr>
          <td>Teslim eden<br><br>İmza</td>
          <td align="right">Teslim alan<br>{htmlKacis(ozet['ad'])}<br>İmza</td>
        </tr></table>
        </body></html>"""
