"""Personel ekleme / düzenleme."""
from PyQt6.QtWidgets import QCheckBox, QLineEdit

import veritabani as db
from araclar.bilesen import SayiKutusu, TarihKutusu
from araclar.mesaj import hata
from diyaloglar.temel import TemelDiyalog


class PersonelDiyalog(TemelDiyalog):
    def __init__(self, ebeveyn, personelId=None):
        self.kayit = db.personelAl(personelId) if personelId else None
        super().__init__(ebeveyn, "Personeli düzenle" if self.kayit else "Yeni personel")
        self.personelId = personelId
        self.yeniPersonelId = None
        k = self.kayit

        self.adKutusu = QLineEdit(k["ad"] if k else "")
        self.adKutusu.setPlaceholderText("Ad Soyad")
        self.telefonKutusu = QLineEdit(k["telefon"] if k else "")
        self.baslangicKutusu = TarihKutusu(k["baslangic"] if k and k["baslangic"] else None)
        self.notKutusu = QLineEdit(k["notlar"] if k else "")
        self.notKutusu.setPlaceholderText("isteğe bağlı (plaka, IBAN vb.)")
        self.aktifKutusu = QCheckBox("Aktif çalışıyor")
        self.aktifKutusu.setChecked(bool(k["aktif"]) if k else True)

        self.form.addRow("Ad Soyad *", self.adKutusu)
        self.form.addRow("Telefon", self.telefonKutusu)
        self.form.addRow("İşe başlama", self.baslangicKutusu)
        self.form.addRow("Not", self.notKutusu)

        if k:
            self.form.addRow("", self.aktifKutusu)
        else:
            # Yeni personelde ilk ücret tarifesi de girilir
            self.saatlikKutusu = SayiKutusu(sonek=" ₺")
            self.kmUcretKutusu = SayiKutusu(sonek=" ₺")
            self.kmUcretKutusu.setToolTip("KM başına ücret ödenmiyorsa 0 bırakın")
            self.form.addRow("Saatlik ücret *", self.saatlikKutusu)
            self.form.addRow("KM ücreti", self.kmUcretKutusu)
            self.onizlemeYaz("Ücretler sonradan değişirse <b>Personel</b> sekmesinden yeni tarihli ücret eklenir; "
                             "eski günler eski ücretle hesaplanmaya devam eder. KM ücreti yoksa 0 bırakın.")
        self.adKutusu.setFocus()

    def kaydet(self):
        ad = " ".join(self.adKutusu.text().split())
        if not ad:
            hata(self, "Eksik bilgi", "Ad soyad girin.")
            return
        if not self.kayit and self.saatlikKutusu.value() <= 0 and self.kmUcretKutusu.value() <= 0:
            hata(self, "Eksik bilgi", "Saatlik ücret ya da KM ücreti girin.")
            return
        with db.islem():
            personelId = db.personelKaydet(self.personelId, ad, self.telefonKutusu.text().strip(),
                                           self.baslangicKutusu.iso(),
                                           self.aktifKutusu.isChecked() if self.kayit else True,
                                           self.notKutusu.text().strip())
            if not self.kayit:
                db.tarifeKaydet(None, personelId, db.ILK_TARIH, self.saatlikKutusu.value(),
                                self.kmUcretKutusu.value())
        self.yeniPersonelId = personelId
        self.accept()
