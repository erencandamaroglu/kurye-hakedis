"""Tek bir günlük kaydı (personel + tarih) ekleme / düzenleme."""
from PyQt6.QtWidgets import QComboBox, QLineEdit

import veritabani as db
from araclar.bicim import RENK, sayi, tarihTr, tl
from araclar.bilesen import PersonelSecici, SayiKutusu, TarihKutusu
from araclar.mesaj import hata, sor
from diyaloglar.temel import TemelDiyalog


class GunDiyalog(TemelDiyalog):
    def __init__(self, ebeveyn, gunId=None, personelId=None, tarih=None):
        self.kayit = db.gunAl(gunId) if gunId else None
        super().__init__(ebeveyn, "Günlük kaydı düzenle" if self.kayit else "Yeni günlük kayıt",
                         silinebilir=bool(self.kayit))
        self.gunId = gunId
        k = self.kayit

        self.personelKutusu = PersonelSecici()
        self.personelKutusu.yenile(sadeceAktif=True, dahilId=k["personelId"] if k else personelId)
        self.tarihKutusu = TarihKutusu(k["tarih"] if k else tarih)
        self.durumKutusu = QComboBox()
        for kod, etiket in db.DURUMLAR.items():
            self.durumKutusu.addItem(etiket, kod)
        self.saatKutusu = SayiKutusu(ondalik=2, sonek=" saat")
        self.kmKutusu = SayiKutusu(ondalik=1, sonek=" km")
        self.ekKutusu = SayiKutusu(sonek=" ₺")
        self.ekKutusu.setToolTip("Prim, bahşiş, ekstra ödeme hakkı gibi o güne ait ek tutar")
        self.odenenKutusu = SayiKutusu(sonek=" ₺")
        self.notKutusu = QLineEdit()
        self.notKutusu.setPlaceholderText("isteğe bağlı")

        self.form.addRow("Personel", self.personelKutusu)
        self.form.addRow("Tarih", self.tarihKutusu)
        self.form.addRow("Durum", self.durumKutusu)
        self.form.addRow("Çalışılan saat", self.saatKutusu)
        self.form.addRow("KM", self.kmKutusu)
        self.form.addRow("Ek tutar (prim vb.)", self.ekKutusu)
        self.form.addRow("O gün ödenen", self.odenenKutusu)
        self.form.addRow("Not", self.notKutusu)

        if k:
            self.durumKutusu.setCurrentIndex(max(self.durumKutusu.findData(k["durum"]), 0))
            self.saatKutusu.setValue(k["saat"])
            self.kmKutusu.setValue(k["km"])
            self.ekKutusu.setValue(k["ek"])
            self.odenenKutusu.setValue(k["odenen"])
            self.notKutusu.setText(k["notlar"])

        for kutu in (self.saatKutusu, self.kmKutusu, self.ekKutusu, self.odenenKutusu):
            kutu.valueChanged.connect(self.onizlemeGuncelle)
        self.personelKutusu.currentIndexChanged.connect(self.onizlemeGuncelle)
        self.tarihKutusu.dateChanged.connect(self.onizlemeGuncelle)
        self.onizlemeGuncelle()
        self.saatKutusu.setFocus()

    def onizlemeGuncelle(self):
        personelId = self.personelKutusu.secili()
        if not personelId:
            self.onizlemeYaz("Önce Personel sekmesinden personel ekleyin.")
            return
        tarife = db.tarifeBul(personelId, self.tarihKutusu.iso())
        saat, km = self.saatKutusu.value(), self.kmKutusu.value()
        ek, odenen = self.ekKutusu.value(), self.odenenKutusu.value()
        if tarife is None:
            self.onizlemeYaz(f"<span style='color:{RENK['odenen']}'><b>Bu tarih için ücret tarifesi yok.</b> "
                             "Personel sekmesinden saatlik ücret girin.</span>")
            return
        saatlik, kmUcret = tarife["saatlik"], tarife["kmUcret"]
        hakedis = saat * saatlik + km * kmUcret + ek
        parcalar = [f"{sayi(saat)} sa × {tl(saatlik)}"]
        if kmUcret or km:
            parcalar.append(f"{sayi(km)} km × {tl(kmUcret)}")
        if ek:
            parcalar.append(f"ek {tl(ek)}")
        fark = hakedis - odenen
        self.onizlemeYaz(
            f"Hakediş: {' + '.join(parcalar)} = <b style='color:{RENK['hakedis']}'>{tl(hakedis)}</b><br>"
            f"Ödenen: <b style='color:{RENK['odenen']}'>{tl(odenen)}</b> &nbsp;·&nbsp; "
            f"Bu günden kalan: <b style='color:{RENK['bakiye']}'>{tl(fark)}</b>")

    def kaydet(self):
        personelId = self.personelKutusu.secili()
        if not personelId:
            hata(self, "Eksik bilgi", "Personel seçin.")
            return
        tarih = self.tarihKutusu.iso()
        baskaKayit = db.gunBul(personelId, tarih)
        if baskaKayit and baskaKayit["id"] != self.gunId:
            if not sor(self, "Kayıt zaten var",
                       f"{self.personelKutusu.currentText()} için {tarihTr(tarih)} tarihinde zaten bir kayıt var.\n"
                       "Üzerine yazılsın mı?", evet="Üzerine yaz", tehlikeli=True):
                return
            if self.gunId:
                db.gunSil(baskaKayit["id"])
        db.gunKaydet(self.gunId, personelId, tarih, self.durumKutusu.currentData(), self.saatKutusu.value(),
                     self.kmKutusu.value(), self.ekKutusu.value(), self.odenenKutusu.value(),
                     self.notKutusu.text().strip())
        self.accept()

    def sil(self):
        if self.gunId and sor(self, "Sil", "Bu günlük kayıt silinsin mi?", evet="Sil", tehlikeli=True):
            db.gunSil(self.gunId)
            self.accept()
