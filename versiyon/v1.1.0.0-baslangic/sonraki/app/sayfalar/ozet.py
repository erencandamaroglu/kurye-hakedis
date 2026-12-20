"""Özet: dönem rakamları ve personel bazında hakediş / ödeme / bakiye tablosu."""
from PyQt6.QtWidgets import QGridLayout, QLabel

import veritabani as db
from araclar.aktarim import excelAktar
from araclar.bicim import RENK, bakiyeRengi, sayi, tl
from araclar.bilesen import DonemSecici, Kart
from araclar.tablo import VERI_ROLU, H, S, Tablo
from sayfalar.temel import TemelSayfa

BASLIKLAR = ["Personel", "Çalışılan gün", "Saat", "KM", "Hakediş", "Ödenen", "Dönem farkı", "Güncel bakiye"]


class OzetSayfasi(TemelSayfa):
    baslik = "Özet"

    def __init__(self, anaPencere):
        super().__init__(anaPencere)
        self.excelSatirlari = []
        self.ustSatir.addStretch()
        self.ustSatir.addWidget(QLabel("Dönem:"))
        self.donemSecici = DonemSecici()
        self.donemSecici.currentIndexChanged.connect(self.yenile)
        self.ustSatir.addWidget(self.donemSecici)
        self.ustSatir.addWidget(self.buton("Excel'e aktar", self.excelaAktar))

        kartlar = QGridLayout()
        kartlar.setSpacing(10)
        self.hakedisKarti = Kart("Dönem hakedişi", RENK["hakedis"])
        self.odenenKarti = Kart("Dönemde ödenen", RENK["odenen"])
        self.bakiyeKarti = Kart("Ödenecek toplam (güncel)", RENK["bakiye"])
        self.calismaKarti = Kart("Çalışma", RENK["yazi"])
        for sira, kart in enumerate((self.hakedisKarti, self.odenenKarti, self.bakiyeKarti, self.calismaKarti)):
            kartlar.addWidget(kart, 0, sira)
        self.duzen.addLayout(kartlar)

        self.tablo = Tablo(BASLIKLAR, sagKolonlar=range(1, 8), uzayanKolon=0)
        self.tablo.cellDoubleClicked.connect(self.cariAc)
        self.duzen.addWidget(self.tablo, 1)
        self.duzen.addWidget(self.ipucuEtiketi(
            "Satıra çift tıklayınca personelin cari ekstresi açılır. "
            "Güncel bakiye + ise personele ödenecek tutar, − ise fazla ödeme / avanstır."))

    def yenile(self):
        self.donemSecici.yenile()
        kosul, parametreler = self.donemSecici.kosul()
        gunOzetleri = {s["personelId"]: s for s in db.sorgu(
            f"SELECT personelId, COUNT(CASE WHEN durum='calisti' THEN 1 END) gun, SUM(saat) saat, SUM(km) km "
            f"FROM gunler WHERE {kosul} GROUP BY personelId", parametreler)}
        cariOzetleri = {s["personelId"]: s for s in db.sorgu(
            f"SELECT personelId, SUM(alacak) hakedis, SUM(borc) odenen FROM vCari "
            f"WHERE tur<>'devir' AND {kosul} GROUP BY personelId", parametreler)}
        bakiyeler = db.bakiyeler()

        satirlar, self.excelSatirlari = [], []
        toplam = dict(gun=0, saat=0.0, km=0.0, hakedis=0.0, odenen=0.0, bakiye=0.0)
        odenecekToplam = fazlaOdenenToplam = 0.0
        bekleyenSayisi = calisanSayisi = 0
        for personel in db.personeller():
            personelId = personel["id"]
            gunOzeti, cariOzeti = gunOzetleri.get(personelId), cariOzetleri.get(personelId)
            bakiye = bakiyeler.get(personelId, 0.0)
            if not personel["aktif"] and not gunOzeti and not cariOzeti and abs(bakiye) < 0.005:
                continue
            gun = gunOzeti["gun"] if gunOzeti else 0
            saat = gunOzeti["saat"] if gunOzeti else 0.0
            km = gunOzeti["km"] if gunOzeti else 0.0
            hakedis = cariOzeti["hakedis"] if cariOzeti else 0.0
            odenen = cariOzeti["odenen"] if cariOzeti else 0.0
            fark = hakedis - odenen
            for anahtar, deger in (("gun", gun), ("saat", saat), ("km", km), ("hakedis", hakedis),
                                   ("odenen", odenen), ("bakiye", bakiye)):
                toplam[anahtar] += deger
            if bakiye > 0.005:
                odenecekToplam += bakiye
                bekleyenSayisi += 1
            elif bakiye < -0.005:
                fazlaOdenenToplam += -bakiye
            if gun:
                calisanSayisi += 1
            ad = personel["ad"] + ("" if personel["aktif"] else "  (pasif)")
            satirlar.append(S([
                H(ad, renk=None if personel["aktif"] else RENK["soluk"]), gun or "", sayi(saat) if saat else "",
                sayi(km) if km else "", H(tl(hakedis), RENK["hakedis"]), H(tl(odenen), RENK["odenen"]),
                tl(fark), H(tl(bakiye), bakiyeRengi(bakiye), kalin=True)], veri=personelId))
            self.excelSatirlari.append([ad, gun, saat, km, hakedis, odenen, fark, bakiye])

        satirlar.append(S(["TOPLAM", toplam["gun"], sayi(toplam["saat"]), sayi(toplam["km"]), tl(toplam["hakedis"]),
                           tl(toplam["odenen"]), tl(toplam["hakedis"] - toplam["odenen"]), tl(toplam["bakiye"])],
                          kalin=True, arkaPlan=RENK["toplam"]))
        self.tablo.doldur(satirlar)

        self.hakedisKarti.ayarla(tl(toplam["hakedis"]), f"{calisanSayisi} personel · {toplam['gun']} iş günü")
        self.odenenKarti.ayarla(tl(toplam["odenen"]), f"Dönem farkı {tl(toplam['hakedis'] - toplam['odenen'])}")
        altMetin = f"{bekleyenSayisi} personel ödeme bekliyor" if bekleyenSayisi else "Bekleyen ödeme yok"
        if fazlaOdenenToplam > 0.005:
            altMetin += f" · fazla ödenen / avans {tl(fazlaOdenenToplam)}"
        self.bakiyeKarti.ayarla(tl(odenecekToplam), altMetin)
        self.calismaKarti.ayarla(f"{sayi(toplam['saat'])} saat", f"{sayi(toplam['km'])} km")

    def cariAc(self, satirNo, _kolon):
        hucre = self.tablo.item(satirNo, 0)
        personelId = hucre.data(VERI_ROLU) if hucre else None
        if personelId:
            self.anaPencere.cariGoster(personelId)

    def excelaAktar(self):
        donemAdi = self.donemSecici.currentText()
        excelAktar(self, f"ozet-{self.donemSecici.donem()}.xlsx", f"Personel Özeti - {donemAdi}", BASLIKLAR,
                   self.excelSatirlari, paraKolonlari=(4, 5, 6, 7))
