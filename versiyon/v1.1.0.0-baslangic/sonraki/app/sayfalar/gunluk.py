"""Günlük giriş: seçilen gün için tüm personelin saat / km / ödenen bilgisini tek tabloda girme."""
from PyQt6.QtCore import QDate, Qt
from PyQt6.QtGui import QColor, QKeySequence, QShortcut
from PyQt6.QtWidgets import QApplication, QHeaderView, QLabel, QPushButton, QTableWidgetItem

import veritabani as db
from araclar.bicim import RENK, bakiyeRengi, sayi, tarihTr, tl, uzunTarih
from araclar.bilesen import TarihKutusu
from araclar.mesaj import hata, secenek
from araclar.tablo import (DUZENLEME_ROLU, VERI_ROLU, GirisDelegate, GirisTablosu, SayiDelegate, SecimDelegate,
                           sabitHucre, sayiHucre)
from sayfalar.temel import TemelSayfa

(K_AD, K_DURUM, K_SAAT, K_KM, K_EK, K_HAKEDIS, K_ODENEN, K_BAKIYE, K_TARIFE, K_NOT) = range(10)
BASLIKLAR = ["Personel", "Durum", "Saat", "KM", "Ek (₺)", "Hakediş", "Ödenen (₺)", "Gün sonu bakiye", "Ücret",
             "Not"]
SAYISAL_KOLONLAR = (K_SAAT, K_KM, K_EK, K_ODENEN)
KOLON_GENISLIKLERI = {K_AD: 190, K_DURUM: 95, K_SAAT: 75, K_KM: 75, K_EK: 95, K_HAKEDIS: 115, K_ODENEN: 115,
                      K_BAKIYE: 135, K_TARIFE: 150}


class GunlukSayfasi(TemelSayfa):
    baslik = "Günlük Giriş"

    def __init__(self, anaPencere):
        super().__init__(anaPencere)
        self.satirBilgileri = []         # her satır için personelId, gunId, ücretler, devreden bakiye
        self.yukleniyor = False
        self.degisiklikVar = False
        self.gosterilenTarih = None

        self.geriButonu = self.buton("◀", lambda: self.gunKaydir(-1), ipucu="Önceki gün")
        self.geriButonu.setFixedWidth(38)
        self.tarihKutusu = TarihKutusu()
        self.tarihKutusu.dateChanged.connect(self.tarihDegisti)
        self.ileriButonu = self.buton("▶", lambda: self.gunKaydir(1), ipucu="Sonraki gün")
        self.ileriButonu.setFixedWidth(38)
        self.gunEtiketi = QLabel()
        self.gunEtiketi.setObjectName("ipucu")
        for parca in (self.geriButonu, self.tarihKutusu, self.ileriButonu,
                      self.buton("Bugün", self.bugeneGit), self.gunEtiketi):
            self.ustSatir.addWidget(parca)
        self.ustSatir.addStretch()
        self.ustSatir.addWidget(self.buton("Ödenen = Hakediş", self.hakedisiOde,
                                           ipucu="Seçili satırlarda (ya da tüm satırlarda) ödenen tutarı "
                                                 "o günün hakedişi kadar yapar"))
        self.kaydetButonu = self.buton("Kaydet", self.kaydet, birincil=True, ipucu="Kısayol: Ctrl+S")
        self.ustSatir.addWidget(self.kaydetButonu)

        self.tablo = GirisTablosu(BASLIKLAR, sayisalKolonlar=SAYISAL_KOLONLAR, metinKolonlari=(K_NOT,))
        self.tablo.setItemDelegateForColumn(K_DURUM, SecimDelegate(self.tablo, db.DURUMLAR))
        self.tablo.setItemDelegateForColumn(K_SAAT, SayiDelegate(self.tablo, 2))
        self.tablo.setItemDelegateForColumn(K_KM, SayiDelegate(self.tablo, 1))
        self.tablo.setItemDelegateForColumn(K_EK, SayiDelegate(self.tablo, 2))
        self.tablo.setItemDelegateForColumn(K_ODENEN, SayiDelegate(self.tablo, 2))
        self.tablo.setItemDelegateForColumn(K_NOT, GirisDelegate(self.tablo))
        for kolon, genislik in KOLON_GENISLIKLERI.items():
            self.tablo.setColumnWidth(kolon, genislik)
        self.tablo.horizontalHeader().setStretchLastSection(True)
        self.tablo.horizontalHeader().setSectionResizeMode(K_AD, QHeaderView.ResizeMode.Interactive)
        self.tablo.itemChanged.connect(self.hucreDegisti)
        self.duzen.addWidget(self.tablo, 1)

        self.toplamEtiketi = QLabel()
        self.toplamEtiketi.setObjectName("toplamSatiri")
        self.duzen.addWidget(self.toplamEtiketi)
        self.duzen.addWidget(self.ipucuEtiketi(
            "Hücreye tıklayıp yazmaya başlayın · Enter alta, Tab sağa geçer · Delete hücreyi temizler · "
            "Boş bırakılan satırlar kaydedilmez · Ücretler Personel sekmesinden yönetilir."))

        kisayol = QShortcut(QKeySequence("Ctrl+S"), self)
        kisayol.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
        kisayol.activated.connect(self.kaydet)

    # ------------------------------------------------------------ yükleme
    def yenile(self):
        if not self.degisiklikVar:
            self.yukle()

    def yukle(self):
        tarih = self.tarihKutusu.iso()
        self.gosterilenTarih = tarih
        self.gunEtiketi.setText(uzunTarih(tarih))
        kayitlar = {k["personelId"]: k for k in db.sorgu("SELECT * FROM gunler WHERE tarih=?", (tarih,))}
        personeller = [p for p in db.personeller() if p["aktif"] or p["id"] in kayitlar]

        self.yukleniyor = True
        oncekiEngel = self.tablo.blockSignals(True)
        self.tablo.setRowCount(0)
        self.tablo.setRowCount(len(personeller))
        self.satirBilgileri = []
        for satirNo, personel in enumerate(personeller):
            personelId = personel["id"]
            kayit = kayitlar.get(personelId)
            tarife = db.tarifeBul(personelId, tarih)
            self.satirBilgileri.append({
                "personelId": personelId,
                "gunId": kayit["id"] if kayit else None,
                "saatlik": tarife["saatlik"] if tarife else 0.0,
                "kmUcret": tarife["kmUcret"] if tarife else 0.0,
                "tarifeVar": tarife is not None,
                "devreden": db.bakiye(personelId, oncesi=tarih) + db.gunDisiNet(personelId, tarih),
            })
            adHucresi = sabitHucre(personel["ad"] + ("" if personel["aktif"] else "  (pasif)"), sagaYasli=False)
            adHucresi.setData(VERI_ROLU, personelId)
            yaziTipi = adHucresi.font()
            yaziTipi.setBold(True)
            adHucresi.setFont(yaziTipi)
            durumKodu = kayit["durum"] if kayit else "calisti"
            durumHucresi = QTableWidgetItem(db.DURUMLAR.get(durumKodu, durumKodu))
            durumHucresi.setData(VERI_ROLU, durumKodu)
            if tarife:
                ucretMetni = f"{tl(tarife['saatlik'])}/sa" + (f" · {tl(tarife['kmUcret'])}/km" if tarife["kmUcret"] else "")
                ucretHucresi = sabitHucre(ucretMetni, sagaYasli=False)
                ucretHucresi.setForeground(QColor(RENK["soluk"]))
            else:
                ucretHucresi = sabitHucre("Ücret girilmemiş!", sagaYasli=False)
                ucretHucresi.setForeground(QColor(RENK["odenen"]))
                ucretHucresi.setToolTip("Personel sekmesinden bu personele ücret ekleyin")

            self.tablo.setItem(satirNo, K_AD, adHucresi)
            self.tablo.setItem(satirNo, K_DURUM, durumHucresi)
            self.tablo.setItem(satirNo, K_SAAT, sayiHucre(kayit["saat"] if kayit else 0))
            self.tablo.setItem(satirNo, K_KM, sayiHucre(kayit["km"] if kayit else 0))
            self.tablo.setItem(satirNo, K_EK, sayiHucre(kayit["ek"] if kayit else 0))
            self.tablo.setItem(satirNo, K_HAKEDIS, sabitHucre())
            self.tablo.setItem(satirNo, K_ODENEN, sayiHucre(kayit["odenen"] if kayit else 0))
            self.tablo.setItem(satirNo, K_BAKIYE, sabitHucre())
            self.tablo.setItem(satirNo, K_TARIFE, ucretHucresi)
            self.tablo.setItem(satirNo, K_NOT, QTableWidgetItem(kayit["notlar"] if kayit else ""))
            self.satirHesapla(satirNo)
        self.tablo.blockSignals(oncekiEngel)
        self.yukleniyor = False
        self.degisiklikDurumu(False)
        if not personeller:
            self.toplamEtiketi.setText("Henüz aktif personel yok. Önce <b>Personel</b> sekmesinden personel ekleyin.")

    # ------------------------------------------------------------ hesaplama
    def deger(self, satirNo, kolon):
        hucre = self.tablo.item(satirNo, kolon)
        try:
            return float(hucre.data(DUZENLEME_ROLU) or 0) if hucre else 0.0
        except (TypeError, ValueError):
            return 0.0

    def satirHakedisi(self, satirNo):
        bilgi = self.satirBilgileri[satirNo]
        return (self.deger(satirNo, K_SAAT) * bilgi["saatlik"] + self.deger(satirNo, K_KM) * bilgi["kmUcret"]
                + self.deger(satirNo, K_EK))

    def satirHesapla(self, satirNo):
        bilgi = self.satirBilgileri[satirNo]
        hakedis = self.satirHakedisi(satirNo)
        bakiye = bilgi["devreden"] + hakedis - self.deger(satirNo, K_ODENEN)
        oncekiEngel = self.tablo.blockSignals(True)
        hakedisHucresi = self.tablo.item(satirNo, K_HAKEDIS)
        hakedisHucresi.setText(tl(hakedis) if abs(hakedis) > 0.004 else "")
        eksikUcret = not bilgi["tarifeVar"] and (self.deger(satirNo, K_SAAT) or self.deger(satirNo, K_KM))
        hakedisHucresi.setForeground(QColor(RENK["odenen"] if eksikUcret else RENK["hakedis"]))
        hakedisHucresi.setToolTip("Bu tarih için ücret girilmemiş" if eksikUcret else "")
        bakiyeHucresi = self.tablo.item(satirNo, K_BAKIYE)
        bakiyeHucresi.setText(tl(bakiye))
        bakiyeHucresi.setForeground(QColor(bakiyeRengi(bakiye)))
        bakiyeHucresi.setToolTip(f"Önceki günlerden devreden: {tl(bilgi['devreden'])}")
        self.tablo.blockSignals(oncekiEngel)

    def toplamGuncelle(self):
        calisan = 0
        saat = km = hakedis = odenen = 0.0
        for satirNo in range(self.tablo.rowCount()):
            satirSaati = self.deger(satirNo, K_SAAT)
            if satirSaati or self.deger(satirNo, K_KM):
                calisan += 1
            saat += satirSaati
            km += self.deger(satirNo, K_KM)
            hakedis += self.satirHakedisi(satirNo)
            odenen += self.deger(satirNo, K_ODENEN)
        metin = (f"<b>{calisan}</b> kişi çalıştı · <b>{sayi(saat)}</b> saat · <b>{sayi(km)}</b> km · "
                 f"Hakediş <b style='color:{RENK['hakedis']}'>{tl(hakedis)}</b> · "
                 f"Ödenen <b style='color:{RENK['odenen']}'>{tl(odenen)}</b> · "
                 f"Fark <b style='color:{RENK['bakiye']}'>{tl(hakedis - odenen)}</b>")
        if self.degisiklikVar:
            metin += f" &nbsp; <b style='color:{RENK['uyari']}'>● Kaydedilmemiş değişiklik var</b>"
        self.toplamEtiketi.setText(metin)

    def degisiklikDurumu(self, durum):
        self.degisiklikVar = durum
        self.kaydetButonu.setText("Kaydet *" if durum else "Kaydet")
        self.toplamGuncelle()

    def hucreDegisti(self, hucre):
        if self.yukleniyor or hucre.column() not in (K_DURUM, K_SAAT, K_KM, K_EK, K_ODENEN, K_NOT):
            return
        self.satirHesapla(hucre.row())
        self.degisiklikDurumu(True)

    # ------------------------------------------------------------ tarih gezinme
    def tarihDegisti(self, _yeniTarih):
        if self.gosterilenTarih and self.degisiklikVar and not self.ayrilabilirMi():
            self.tarihKutusu.blockSignals(True)
            self.tarihKutusu.isoAyarla(self.gosterilenTarih)
            self.tarihKutusu.blockSignals(False)
            return
        self.yukle()

    def gunKaydir(self, gunSayisi):
        self.tarihKutusu.setDate(self.tarihKutusu.date().addDays(gunSayisi))

    def bugeneGit(self):
        self.tarihKutusu.setDate(QDate.currentDate())

    def ayrilabilirMi(self):
        if not self.degisiklikVar:
            return True
        cevap = secenek(self, "Kaydedilmemiş değişiklikler",
                        f"{tarihTr(self.gosterilenTarih)} için yaptığınız değişiklikler kaydedilmedi.",
                        ["Kaydet", "Kaydetmeden devam et", "Vazgeç"])
        if cevap == 0:
            return self.kaydet()
        if cevap == 1:
            self.degisiklikDurumu(False)
            return True
        return False

    # ------------------------------------------------------------ işlemler
    def acikEditoruKapat(self):
        """Hücrede yazılmakta olan değer varsa tabloya işler."""
        odaktaki = QApplication.focusWidget()
        if odaktaki is not None and odaktaki is not self.tablo and self.tablo.isAncestorOf(odaktaki):
            self.tablo.setFocus()

    def hakedisiOde(self):
        self.acikEditoruKapat()
        if not self.tablo.rowCount():
            return
        seciliSatirlar = sorted({indeks.row() for indeks in self.tablo.selectedIndexes()})
        if len(seciliSatirlar) <= 1:
            secenekler = ["Tüm personel"]
            if seciliSatirlar:
                secenekler.append(f"Sadece {self.tablo.item(seciliSatirlar[0], K_AD).text()}")
            secenekler.append("Vazgeç")
            cevap = secenek(self, "Ödenen = Hakediş", "Ödenen tutar o günün hakedişi kadar yapılsın. Kimler için?",
                            secenekler)
            if cevap == len(secenekler) - 1:
                return
            if cevap == 0:
                seciliSatirlar = list(range(self.tablo.rowCount()))
        for satirNo in seciliSatirlar:
            hakedis = round(self.satirHakedisi(satirNo), 2)
            if hakedis > 0:
                self.tablo.item(satirNo, K_ODENEN).setData(DUZENLEME_ROLU, hakedis)

    def kaydet(self):
        self.acikEditoruKapat()
        tarih = self.gosterilenTarih
        if not tarih:
            return True
        kaydedilen = silinen = 0
        try:
            with db.islem():
                for satirNo, bilgi in enumerate(self.satirBilgileri):
                    durum = self.tablo.item(satirNo, K_DURUM).data(VERI_ROLU) or "calisti"
                    saat, km = self.deger(satirNo, K_SAAT), self.deger(satirNo, K_KM)
                    ek, odenen = self.deger(satirNo, K_EK), self.deger(satirNo, K_ODENEN)
                    notlar = (self.tablo.item(satirNo, K_NOT).text() or "").strip()
                    bos = durum == "calisti" and not any((saat, km, ek, odenen)) and not notlar
                    if bos:
                        if bilgi["gunId"]:
                            db.gunSil(bilgi["gunId"])
                            silinen += 1
                        continue
                    db.gunKaydet(bilgi["gunId"], bilgi["personelId"], tarih, durum, saat, km, ek, odenen, notlar)
                    kaydedilen += 1
        except Exception as hataNesnesi:  # noqa: BLE001 — kullanıcıya gösterilir
            hata(self, "Kaydedilemedi", str(hataNesnesi))
            return False
        self.degisiklikDurumu(False)
        self.yukle()
        mesaj = f"{tarihTr(tarih)} kaydedildi · {kaydedilen} kayıt"
        if silinen:
            mesaj += f" · {silinen} boşaltılan kayıt silindi"
        self.anaPencere.durumMesaji(mesaj)
        return True
