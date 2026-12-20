"""Kayıtlar: tüm günlük kayıtların filtrelenebilir listesi."""
from PyQt6.QtWidgets import QLabel

import veritabani as db
from araclar.aktarim import excelAktar
from araclar.bicim import RENK, haftaGunu, sayi, tarihTr, tl
from araclar.bilesen import DonemSecici, PersonelSecici
from araclar.mesaj import bilgi, sor
from araclar.tablo import H, S, Tablo
from diyaloglar.gun import GunDiyalog
from sayfalar.temel import TemelSayfa

BASLIKLAR = ["Tarih", "Gün", "Personel", "Durum", "Saat", "KM", "Saatlik", "KM ücreti", "Ek", "Hakediş", "Ödenen",
             "Not"]


class KayitlarSayfasi(TemelSayfa):
    baslik = "Kayıtlar"

    def __init__(self, anaPencere):
        super().__init__(anaPencere)
        self.excelSatirlari = []
        self.ustSatir.addWidget(QLabel("Personel:"))
        self.personelSecici = PersonelSecici()
        self.personelSecici.currentIndexChanged.connect(self.yenile)
        self.ustSatir.addWidget(self.personelSecici)
        self.ustSatir.addWidget(QLabel("Dönem:"))
        self.donemSecici = DonemSecici()
        self.donemSecici.currentIndexChanged.connect(self.yenile)
        self.ustSatir.addWidget(self.donemSecici)
        self.ustSatir.addStretch()
        self.ustSatir.addWidget(self.buton("+ Kayıt ekle", self.ekle, birincil=True))
        self.ustSatir.addWidget(self.buton("Düzenle", self.duzenle))
        self.ustSatir.addWidget(self.buton("Sil", self.sil))
        self.ustSatir.addWidget(self.buton("Excel'e aktar", self.excelaAktar))

        self.tablo = Tablo(BASLIKLAR, sagKolonlar=range(4, 11), uzayanKolon=11)
        self.tablo.cellDoubleClicked.connect(lambda *_: self.duzenle())
        self.duzen.addWidget(self.tablo, 1)
        self.duzen.addWidget(self.ipucuEtiketi(
            "Çift tıklayınca kayıt düzenlenir. Bir günün tüm personelini birlikte girmek için "
            "Günlük Giriş sekmesini kullanın."))

    def yenile(self):
        self.personelSecici.yenile(tumuSecenegi=True)
        self.donemSecici.yenile()
        kosul, parametreler = self.donemSecici.kosul()
        kosullar, tumParametreler = [kosul], list(parametreler)
        personelId = self.personelSecici.secili()
        if personelId:
            kosullar.append("personelId=?")
            tumParametreler.append(personelId)
        kayitlar = db.sorgu(f"SELECT * FROM vGun WHERE {' AND '.join(kosullar)} ORDER BY tarih DESC, ad",
                            tumParametreler)

        satirlar, self.excelSatirlari = [], []
        toplam = dict(saat=0.0, km=0.0, ek=0.0, hakedis=0.0, odenen=0.0)
        for k in kayitlar:
            calismadi = k["durum"] != "calisti"
            for anahtar in toplam:
                toplam[anahtar] += k[anahtar]
            durumAdi = db.DURUMLAR.get(k["durum"], k["durum"])
            satirlar.append(S([
                tarihTr(k["tarih"]), haftaGunu(k["tarih"]), k["ad"],
                H(durumAdi, RENK["uyari"] if calismadi else RENK["soluk"]),
                sayi(k["saat"]) if k["saat"] else "", sayi(k["km"]) if k["km"] else "",
                H(tl(k["saatlik"]), RENK["soluk"]), H(tl(k["kmUcret"]) if k["kmUcret"] else "–", RENK["soluk"]),
                tl(k["ek"]) if k["ek"] else "", H(tl(k["hakedis"]), RENK["hakedis"]),
                H(tl(k["odenen"]) if k["odenen"] else "", RENK["odenen"]), H(k["notlar"], RENK["soluk"])],
                veri=k["id"]))
            self.excelSatirlari.append([tarihTr(k["tarih"]), haftaGunu(k["tarih"]), k["ad"], durumAdi, k["saat"],
                                        k["km"], k["saatlik"], k["kmUcret"], k["ek"], k["hakedis"], k["odenen"],
                                        k["notlar"]])
        if kayitlar:
            satirlar.append(S([f"TOPLAM ({len(kayitlar)} kayıt)", "", "", "", sayi(toplam["saat"]),
                               sayi(toplam["km"]), "", "", tl(toplam["ek"]), tl(toplam["hakedis"]),
                               tl(toplam["odenen"]), ""], kalin=True, arkaPlan=RENK["toplam"]))
        self.tablo.doldur(satirlar)

    def ekle(self):
        if not db.personeller(sadeceAktif=True):
            bilgi(self, "Personel yok", "Önce Personel sekmesinden personel ekleyin.")
            return
        if GunDiyalog(self, personelId=self.personelSecici.secili()).exec():
            self.yenile()

    def duzenle(self):
        gunId = self.tablo.seciliVeri()
        if gunId and GunDiyalog(self, gunId=gunId).exec():
            self.yenile()

    def sil(self):
        gunId = self.tablo.seciliVeri()
        if not gunId:
            return
        if sor(self, "Sil", "Seçili günlük kayıt silinsin mi?", evet="Sil", tehlikeli=True):
            db.gunSil(gunId)
            self.yenile()

    def excelaAktar(self):
        personelAdi = self.personelSecici.currentText()
        excelAktar(self, f"kayitlar-{self.donemSecici.donem()}.xlsx",
                   f"Günlük Kayıtlar - {personelAdi} - {self.donemSecici.currentText()}", BASLIKLAR,
                   self.excelSatirlari, paraKolonlari=(6, 7, 8, 9, 10))
