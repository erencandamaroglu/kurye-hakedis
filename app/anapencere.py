"""Ana pencere: sekmeler, sekmeler arası geçiş ve güncelleme düğmesi."""
import threading

from PyQt6.QtCore import QUrl, pyqtSignal
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import QHBoxLayout, QMainWindow, QPushButton, QTabWidget, QWidget

import surum
import veritabani as db
from araclar import guncelleme
from araclar.mesaj import bilgi, hata, sor
from sayfalar.ayarlar import AyarlarSayfasi
from sayfalar.cari import CariSayfasi
from sayfalar.gunluk import GunlukSayfasi
from sayfalar.kayitlar import KayitlarSayfasi
from sayfalar.ozet import OzetSayfasi
from sayfalar.personel import PersonelSayfasi
from stil import simge


class AnaPencere(QMainWindow):
    arkaPlanBitti = pyqtSignal(object, object, object)   # (devam işlevi, sonuç, hata)

    def __init__(self):
        super().__init__()
        self.arkaPlanBitti.connect(self.arkaPlanSonucu)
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
        self.guncelleButonu = QPushButton("Güncelle")
        self.guncelleButonu.setToolTip(f"Yeni sürüm var mı diye GitHub'a bakar (sizdeki sürüm: {surum.SURUM})")
        self.guncelleButonu.clicked.connect(lambda _isaret=False: self.guncellemeDenetle())
        kose = QWidget()
        koseDuzeni = QHBoxLayout(kose)
        koseDuzeni.setContentsMargins(0, 4, 18, 4)
        koseDuzeni.addWidget(self.guncelleButonu)
        self.sekmeler.setCornerWidget(kose)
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

    # ------------------------------------------------------------ güncelleme
    def arkaPlanda(self, butonYazisi, islev, devam):
        """islev'i arayüzü dondurmadan çalıştırır, bitince devam(sonuç) çağrılır."""
        self.guncelleButonu.setEnabled(False)
        self.guncelleButonu.setText(butonYazisi)

        def calis():
            sonuc = hataNesnesi = None
            try:
                sonuc = islev()
            except Exception as yakalanan:  # noqa: BLE001 — arayüzde gösterilir
                hataNesnesi = yakalanan
            try:
                self.arkaPlanBitti.emit(devam, sonuc, hataNesnesi)
            except RuntimeError:
                pass  # pencere bu arada kapatılmış

        threading.Thread(target=calis, daemon=True).start()

    def arkaPlanSonucu(self, devam, sonuc, hataNesnesi):
        self.guncelleButonu.setEnabled(True)
        self.guncelleButonu.setText("Güncelle")
        if not self.isVisible():
            return
        if hataNesnesi is not None:
            hata(self, "Güncelleme", str(hataNesnesi))
            return
        devam(sonuc)

    def guncellemeDenetle(self):
        self.arkaPlanda("Denetleniyor…", guncelleme.denetle, self.guncellemeSor)

    def guncellemeSor(self, yeni):
        if yeni is None:
            bilgi(self, "Güncelleme", f"Programınız güncel (sürüm {surum.SURUM}).")
            return
        metin = f"Yeni sürüm var: {yeni['surum']}  (sizdeki: {surum.SURUM})\n\n{yeni['yenilikler']}\n\n"
        if (db.KOK / ".git").exists():
            bilgi(self, "Güncelleme", metin + "Bu klasör bir git deposu; güncellemek için 'git pull' kullanın.")
        elif yeni["paket"] != surum.PAKET:
            yol = ("KuryeHakedis.exe yeniden indirilmeli. Programı kapatıp yeni exe'yi eskisinin yerine koyun"
                   if db.EXE_MI else "programın ZIP'i yeniden indirilmeli. Programı kapatıp ZIP'i aynı yere çıkarın ve "
                   "kurulum.bat'ı çalıştırın")
            if sor(self, "Güncelleme", f"{metin}Bu sürüm için {yol}; kayıtlarınız korunur.", evet="İndirme sayfasını aç"):
                QDesktopServices.openUrl(QUrl(guncelleme.SAYFA))
        elif sor(self, "Güncelleme", metin + "Şimdi güncellensin mi? Önce verileriniz yedeklenir, sonra program "
                 "yeniden açılır.", evet="Güncelle"):
            self.arkaPlanda("İndiriliyor…", lambda: guncelleme.hazirla(yeni), self.guncellemeUygula)

    def guncellemeUygula(self, _sonuc):
        if not self.sayfalar[self.sekmeler.currentIndex()].ayrilabilirMi():
            return
        try:
            db.yedekle("guncelleme-oncesi")
            guncelleme.uygula()
        except Exception as hataNesnesi:  # noqa: BLE001 — kullanıcıya gösterilir
            hata(self, "Güncelleme", str(hataNesnesi))
            return
        self.close()
        guncelleme.yenidenBaslat()

    def closeEvent(self, olay):
        if not self.sayfalar[self.sekmeler.currentIndex()].ayrilabilirMi():
            olay.ignore()
            return
        db.kapat()
        olay.accept()
