"""Personelin ücret tarifesi (belirli tarihten itibaren geçerli saatlik ücret ve KM ücreti)."""
from PyQt6.QtWidgets import QCheckBox, QLabel

import veritabani as db
from araclar.bicim import bugunIso
from araclar.bilesen import SayiKutusu, TarihKutusu
from araclar.mesaj import hata, sor
from diyaloglar.temel import TemelDiyalog


class TarifeDiyalog(TemelDiyalog):
    def __init__(self, ebeveyn, personelId, tarifeId=None):
        self.kayit = db.tarifeAl(tarifeId) if tarifeId else None
        super().__init__(ebeveyn, "Ücreti düzenle" if self.kayit else "Yeni ücret", silinebilir=bool(self.kayit))
        self.personelId = personelId
        self.tarifeId = tarifeId
        k = self.kayit
        personel = db.personelAl(personelId)

        ilkTarifeMi = bool(k) and k["tarih"] <= db.ILK_TARIH
        self.baslangictanKutusu = QCheckBox("Başlangıçtan beri geçerli")
        self.baslangictanKutusu.setChecked(ilkTarifeMi)
        self.tarihKutusu = TarihKutusu(k["tarih"] if k and not ilkTarifeMi else bugunIso())
        self.tarihKutusu.setEnabled(not ilkTarifeMi)
        self.baslangictanKutusu.toggled.connect(lambda isaretli: self.tarihKutusu.setEnabled(not isaretli))
        self.saatlikKutusu = SayiKutusu(sonek=" ₺")
        self.kmUcretKutusu = SayiKutusu(sonek=" ₺")
        if k:
            self.saatlikKutusu.setValue(k["saatlik"])
            self.kmUcretKutusu.setValue(k["kmUcret"])
        else:
            guncel = db.tarifeBul(personelId, "9999-12-31")
            if guncel:
                self.saatlikKutusu.setValue(guncel["saatlik"])
                self.kmUcretKutusu.setValue(guncel["kmUcret"])

        self.form.addRow("Personel", QLabel(f"<b>{personel['ad']}</b>"))
        self.form.addRow("Geçerlilik tarihi", self.tarihKutusu)
        self.form.addRow("", self.baslangictanKutusu)
        self.form.addRow("Saatlik ücret", self.saatlikKutusu)
        self.form.addRow("KM ücreti", self.kmUcretKutusu)
        self.onizlemeYaz("Bu ücret seçilen tarihten itibaren (yeni bir ücret girilene kadar) geçerlidir. "
                         "Önceki günler eski ücretle hesaplanır. KM ücreti yoksa 0 bırakın.")
        self.saatlikKutusu.setFocus()

    def kaydet(self):
        tarih = db.ILK_TARIH if self.baslangictanKutusu.isChecked() else self.tarihKutusu.iso()
        if self.saatlikKutusu.value() <= 0 and self.kmUcretKutusu.value() <= 0:
            hata(self, "Eksik bilgi", "Saatlik ücret ya da KM ücreti girin.")
            return
        db.tarifeKaydet(self.tarifeId, self.personelId, tarih, self.saatlikKutusu.value(), self.kmUcretKutusu.value())
        self.accept()

    def sil(self):
        if not self.tarifeId:
            return
        uyari = "Bu ücret satırı silinsin mi?"
        if len(db.tarifeler(self.personelId)) <= 1:
            uyari += "\n\nBu personelin başka ücreti yok; silerseniz günlerin hakedişi 0 hesaplanır."
        if sor(self, "Sil", uyari, evet="Sil", tehlikeli=True):
            db.tarifeSil(self.tarifeId)
            self.accept()
