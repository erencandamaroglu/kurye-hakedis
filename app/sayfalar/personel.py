"""Personel: personel listesi ve her personelin tarihli ücret tarifesi."""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QCheckBox, QHBoxLayout, QLabel, QSplitter, QVBoxLayout, QWidget

import veritabani as db
from araclar.bicim import RENK, bakiyeRengi, bugunIso, tarihTr, tl
from araclar.mesaj import sor
from araclar.tablo import H, S, Tablo
from diyaloglar.personel import PersonelDiyalog
from diyaloglar.tarife import TarifeDiyalog
from sayfalar.temel import TemelSayfa

PERSONEL_BASLIKLARI = ["Personel", "Telefon", "İşe başlama", "Saatlik", "KM ücreti", "Durum", "Güncel bakiye", "Not"]


class PersonelSayfasi(TemelSayfa):
    baslik = "Personel"

    def __init__(self, anaPencere):
        super().__init__(anaPencere)
        self.ustSatir.addStretch()
        self.ustSatir.addWidget(self.buton("+ Yeni personel", self.personelEkle, birincil=True))
        self.ustSatir.addWidget(self.buton("Düzenle", self.personelDuzenle))
        self.aktiflikButonu = self.buton("Pasif yap", self.aktiflikDegistir,
                                         ipucu="İşten ayrılan personeli pasif yapın; geçmiş kayıtları korunur")
        self.ustSatir.addWidget(self.aktiflikButonu)
        self.ustSatir.addWidget(self.buton("Sil", self.personelSil))

        bolucu = QSplitter(Qt.Orientation.Vertical)
        bolucu.setChildrenCollapsible(False)

        ust = QWidget()
        ustDuzen = QVBoxLayout(ust)
        ustDuzen.setContentsMargins(0, 0, 0, 0)
        self.pasifKutusu = QCheckBox("Pasif personeli de göster")
        self.pasifKutusu.setChecked(True)
        self.pasifKutusu.toggled.connect(self.yenile)
        ustDuzen.addWidget(self.pasifKutusu)
        self.personelTablosu = Tablo(PERSONEL_BASLIKLARI, sagKolonlar=(3, 4, 6), uzayanKolon=7)
        self.personelTablosu.itemSelectionChanged.connect(self.tarifeDoldur)
        self.personelTablosu.cellDoubleClicked.connect(lambda *_: self.personelDuzenle())
        ustDuzen.addWidget(self.personelTablosu, 1)
        bolucu.addWidget(ust)

        alt = QWidget()
        altDuzen = QVBoxLayout(alt)
        altDuzen.setContentsMargins(0, 6, 0, 0)
        tarifeUstSatiri = QHBoxLayout()
        self.tarifeBasligi = QLabel("Ücret geçmişi")
        self.tarifeBasligi.setObjectName("altBaslik")
        tarifeUstSatiri.addWidget(self.tarifeBasligi)
        tarifeUstSatiri.addStretch()
        tarifeUstSatiri.addWidget(self.buton("+ Yeni ücret", self.tarifeEkle,
                                             ipucu="Zam / ücret değişikliği: hangi tarihten itibaren geçerli?"))
        tarifeUstSatiri.addWidget(self.buton("Düzenle", self.tarifeDuzenle))
        altDuzen.addLayout(tarifeUstSatiri)
        self.tarifeTablosu = Tablo(["Geçerlilik", "Saatlik ücret", "KM ücreti", ""], sagKolonlar=(1, 2),
                                   uzayanKolon=3)
        self.tarifeTablosu.cellDoubleClicked.connect(lambda *_: self.tarifeDuzenle())
        altDuzen.addWidget(self.tarifeTablosu, 1)
        altDuzen.addWidget(self.ipucuEtiketi(
            "Her ücret satırı o tarihten itibaren geçerlidir. Zam yapıldığında mevcut satırı değiştirmeyin; "
            "yeni tarihli satır ekleyin — böylece eski günler eski ücretle hesaplanmaya devam eder."))
        bolucu.addWidget(alt)
        bolucu.setSizes([520, 260])
        self.duzen.addWidget(bolucu, 1)

    # ------------------------------------------------------------ yükleme
    def yenile(self):
        seciliId = self.personelTablosu.seciliVeri()
        bakiyeler = db.bakiyeler()
        satirlar = []
        for personel in db.personeller():
            if not personel["aktif"] and not self.pasifKutusu.isChecked():
                continue
            tarife = db.tarifeBul(personel["id"], "9999-12-31")
            bakiye = bakiyeler.get(personel["id"], 0.0)
            soluk = None if personel["aktif"] else RENK["soluk"]
            satirlar.append(S([
                H(personel["ad"], soluk, kalin=True), personel["telefon"], tarihTr(personel["baslangic"]),
                tl(tarife["saatlik"]) if tarife else H("yok", RENK["odenen"]),
                tl(tarife["kmUcret"]) if tarife and tarife["kmUcret"] else "–",
                H("Aktif", RENK["hakedis"]) if personel["aktif"] else H("Pasif", RENK["soluk"]),
                H(tl(bakiye), bakiyeRengi(bakiye)), H(personel["notlar"], RENK["soluk"])],
                veri=personel["id"], renk=soluk))
        self.personelTablosu.blockSignals(True)
        self.personelTablosu.doldur(satirlar)
        if not (seciliId and self.personelTablosu.veriSec(seciliId)) and satirlar:
            self.personelTablosu.selectRow(0)
        self.personelTablosu.blockSignals(False)
        self.tarifeDoldur()

    def tarifeDoldur(self):
        personelId = self.personelTablosu.seciliVeri()
        if not personelId:
            self.tarifeBasligi.setText("Ücret geçmişi")
            self.tarifeTablosu.doldur([])
            self.aktiflikButonu.setText("Pasif yap")
            return
        personel = db.personelAl(personelId)
        self.aktiflikButonu.setText("Pasif yap" if personel["aktif"] else "Aktif yap")
        self.tarifeBasligi.setText(f"Ücret geçmişi — {personel['ad']}")
        satirlar = []
        bugunGecerli = db.tarifeBul(personelId, bugunIso())
        for tarife in db.tarifeler(personelId):
            gecerlilik = ("Başlangıçtan beri" if tarife["tarih"] <= db.ILK_TARIH
                          else f"{tarihTr(tarife['tarih'])} tarihinden itibaren")
            if bugunGecerli and tarife["id"] == bugunGecerli["id"]:
                durum = H("● şu an geçerli", RENK["hakedis"])
            elif tarife["tarih"] > bugunIso():
                durum = H("ileri tarihli", RENK["uyari"])
            else:
                durum = H("eski", RENK["soluk"])
            satirlar.append(S([gecerlilik, tl(tarife["saatlik"]),
                               tl(tarife["kmUcret"]) if tarife["kmUcret"] else "–", durum], veri=tarife["id"]))
        self.tarifeTablosu.doldur(satirlar)

    # ------------------------------------------------------------ personel işlemleri
    def personelEkle(self):
        diyalog = PersonelDiyalog(self)
        if diyalog.exec():
            self.yenile()
            self.personelTablosu.veriSec(diyalog.yeniPersonelId)

    def personelDuzenle(self):
        personelId = self.personelTablosu.seciliVeri()
        if personelId and PersonelDiyalog(self, personelId).exec():
            self.yenile()

    def aktiflikDegistir(self):
        personelId = self.personelTablosu.seciliVeri()
        if not personelId:
            return
        personel = db.personelAl(personelId)
        if personel["aktif"]:
            bakiye = db.bakiye(personelId)
            uyari = f"{personel['ad']} pasif yapılsın mı?\n\nGünlük girişte görünmez, geçmiş kayıtları korunur."
            if abs(bakiye) >= 0.005:
                uyari += f"\n\nDikkat: hesabı kapanmamış ({tl(bakiye)})."
            if not sor(self, "Pasif yap", uyari, evet="Pasif yap"):
                return
        db.personelAktiflik(personelId, not personel["aktif"])
        self.yenile()

    def personelSil(self):
        personelId = self.personelTablosu.seciliVeri()
        if not personelId:
            return
        personel = db.personelAl(personelId)
        gunSayisi, hareketSayisi = db.personelKayitSayisi(personelId)
        uyari = f"{personel['ad']} silinsin mi?"
        if gunSayisi or hareketSayisi:
            uyari += (f"\n\nBu personelin {gunSayisi} günlük kaydı ve {hareketSayisi} cari hareketi var; "
                      "HEPSİ kalıcı olarak silinir.\n\nİşten ayrıldıysa silmek yerine 'Pasif yap' önerilir.")
        if not sor(self, "Personeli sil", uyari, evet="Kalıcı olarak sil", tehlikeli=True):
            return
        db.yedekle("silme-oncesi")
        db.personelSil(personelId)
        self.anaPencere.durumMesaji(f"{personel['ad']} silindi (silmeden önce yedek alındı).")
        self.yenile()

    # ------------------------------------------------------------ ücret işlemleri
    def tarifeEkle(self):
        personelId = self.personelTablosu.seciliVeri()
        if personelId and TarifeDiyalog(self, personelId).exec():
            self.yenile()

    def tarifeDuzenle(self):
        personelId = self.personelTablosu.seciliVeri()
        tarifeId = self.tarifeTablosu.seciliVeri()
        if personelId and tarifeId and TarifeDiyalog(self, personelId, tarifeId).exec():
            self.yenile()
