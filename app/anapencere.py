"""Ana pencere: sekmeler ve sekmeler arası geçiş."""
from PyQt6.QtWidgets import QMainWindow, QTabWidget

import veritabani as db
from sayfalar.ayarlar import AyarlarSayfasi
from sayfalar.cari import CariSayfasi
from sayfalar.gunluk import GunlukSayfasi
from sayfalar.kayitlar import KayitlarSayfasi
from sayfalar.ozet import OzetSayfasi
from sayfalar.personel import PersonelSayfasi
from stil import simge


class AnaPencere(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowIcon(simge())
        self.resize(1280, 800)

        self.sekmeler = QTabWidget()
        self.sekmeler.setDocumentMode(True)
        self.ozet = OzetSayfasi(self)
        self.gunluk = GunlukSayfasi(self)
        self.kayitlar = KayitlarSayfasi(self)
        self.cari = CariSayfasi(self)
        self.personel = PersonelSayfasi(self)
        self.ayarlar = AyarlarSayfasi(self)
        self.sayfalar = [self.ozet, self.gunluk, self.kayitlar, self.cari, self.personel, self.ayarlar]
        for sayfa in self.sayfalar:
            self.sekmeler.addTab(sayfa, sayfa.baslik)
        self.setCentralWidget(self.sekmeler)
        self.oncekiSekme = 0
        self.sekmeler.currentChanged.connect(self.sekmeDegisti)

        self.basligiGuncelle()
        ilkSekme = self.personel if not db.personeller() else self.gunluk
        self.sekmeler.setCurrentWidget(ilkSekme)
        ilkSekme.yenile()
        self.oncekiSekme = self.sekmeler.currentIndex()
        if not db.personeller():
            self.durumMesaji("Hoş geldiniz! Başlamak için '+ Yeni personel' ile personel ekleyin.", 0)

    def basligiGuncelle(self):
        firma = db.ayarAl("firmaAdi", "")
        self.setWindowTitle("Kurye Hakediş" + (f" — {firma}" if firma else ""))

    def durumMesaji(self, mesaj, sure=6000):
        self.statusBar().showMessage(mesaj, sure)

    def sekmeDegisti(self, yeniSira):
        oncekiSayfa = self.sayfalar[self.oncekiSekme]
        if yeniSira != self.oncekiSekme and not oncekiSayfa.ayrilabilirMi():
            self.sekmeler.blockSignals(True)
            self.sekmeler.setCurrentIndex(self.oncekiSekme)
            self.sekmeler.blockSignals(False)
            return
        self.oncekiSekme = yeniSira
        self.sayfalar[yeniSira].yenile()

    def cariGoster(self, personelId):
        self.sekmeler.setCurrentWidget(self.cari)
        if self.sekmeler.currentWidget() is self.cari:
            self.cari.personelGoster(personelId)

    def closeEvent(self, olay):
        if not self.sayfalar[self.sekmeler.currentIndex()].ayrilabilirMi():
            olay.ignore()
            return
        db.kapat()
        olay.accept()
