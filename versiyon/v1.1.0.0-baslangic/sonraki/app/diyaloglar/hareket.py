"""Cari hareket: ödeme, avans, prim, kesinti, devir."""
from PyQt6.QtWidgets import QComboBox, QLineEdit

import veritabani as db
from araclar.bicim import bakiyeMetni, bakiyeRengi
from araclar.bilesen import PersonelSecici, SayiKutusu, TarihKutusu
from araclar.mesaj import hata, sor
from diyaloglar.temel import TemelDiyalog

TUR_ACIKLAMALARI = {
    "odeme": "Personele yapılan ödeme. Bakiyeyi azaltır.",
    "avans": "Personele verilen avans. Bakiyeyi azaltır.",
    "prim": "Personele ek hakediş (prim, ikramiye vb.). Bakiyeyi artırır.",
    "kesinti": "Personelin hakedişinden kesinti (ceza, hasar vb.). Bakiyeyi azaltır.",
    "devir": "Programa geçmeden önceki bakiye. + ise personele borçlusunuz, − ise personel size borçlu.",
}


class HareketDiyalog(TemelDiyalog):
    def __init__(self, ebeveyn, hareketId=None, personelId=None, tur="odeme", tutar=0.0):
        self.kayit = db.hareketAl(hareketId) if hareketId else None
        super().__init__(ebeveyn, "Cari hareketi düzenle" if self.kayit else "Yeni cari hareket",
                         silinebilir=bool(self.kayit))
        self.hareketId = hareketId
        k = self.kayit

        self.personelKutusu = PersonelSecici()
        self.personelKutusu.yenile(sadeceAktif=True, dahilId=k["personelId"] if k else personelId)
        self.tarihKutusu = TarihKutusu(k["tarih"] if k else None)
        self.turKutusu = QComboBox()
        for kod, etiket in db.TURLER.items():
            self.turKutusu.addItem(etiket, kod)
        self.tutarKutusu = SayiKutusu(sonek=" ₺", eksiOlabilir=True)
        self.aciklamaKutusu = QLineEdit()
        self.aciklamaKutusu.setPlaceholderText("örn. Kasım maaşı, nakit, havale…")

        self.form.addRow("Personel", self.personelKutusu)
        self.form.addRow("Tarih", self.tarihKutusu)
        self.form.addRow("Tür", self.turKutusu)
        self.form.addRow("Tutar", self.tutarKutusu)
        self.form.addRow("Açıklama", self.aciklamaKutusu)

        self.turKutusu.setCurrentIndex(max(self.turKutusu.findData(k["tur"] if k else tur), 0))
        self.tutarKutusu.setValue(k["tutar"] if k else round(tutar, 2))
        if k:
            self.aciklamaKutusu.setText(k["aciklama"])

        self.turKutusu.currentIndexChanged.connect(self.onizlemeGuncelle)
        self.tutarKutusu.valueChanged.connect(self.onizlemeGuncelle)
        self.personelKutusu.currentIndexChanged.connect(self.onizlemeGuncelle)
        self.onizlemeGuncelle()
        self.tutarKutusu.setFocus()

    def onizlemeGuncelle(self):
        personelId = self.personelKutusu.secili()
        tur = self.turKutusu.currentData()
        tutar = self.tutarKutusu.value()
        if not personelId:
            self.onizlemeYaz("Önce Personel sekmesinden personel ekleyin.")
            return
        mevcutBakiye = db.bakiye(personelId)
        if self.kayit and self.kayit["personelId"] == personelId:
            eskiAlacak, eskiBorc = db.hareketEtki(self.kayit["tur"], self.kayit["tutar"])
            mevcutBakiye -= eskiAlacak - eskiBorc
        alacak, borc = db.hareketEtki(tur, tutar)
        yeniBakiye = mevcutBakiye + alacak - borc
        self.onizlemeYaz(
            f"{TUR_ACIKLAMALARI[tur]}<br>"
            f"Şu anki bakiye: <b style='color:{bakiyeRengi(mevcutBakiye)}'>{bakiyeMetni(mevcutBakiye)}</b><br>"
            f"Kayıttan sonra: <b style='color:{bakiyeRengi(yeniBakiye)}'>{bakiyeMetni(yeniBakiye)}</b>")

    def kaydet(self):
        personelId = self.personelKutusu.secili()
        tur = self.turKutusu.currentData()
        tutar = self.tutarKutusu.value()
        if not personelId:
            hata(self, "Eksik bilgi", "Personel seçin.")
            return
        if abs(tutar) < 0.005:
            hata(self, "Eksik bilgi", "Tutar girin.")
            return
        if tutar < 0 and tur != "devir":
            hata(self, "Geçersiz tutar", "Eksi tutar yalnızca Devir için girilebilir.\n"
                                         "Bakiyeyi azaltmak için 'Ödeme' ya da 'Kesinti' seçin.")
            return
        db.hareketKaydet(self.hareketId, personelId, self.tarihKutusu.iso(), tur, tutar,
                         self.aciklamaKutusu.text().strip())
        self.accept()

    def sil(self):
        if self.hareketId and sor(self, "Sil", "Bu cari hareket silinsin mi?", evet="Sil", tehlikeli=True):
            db.hareketSil(self.hareketId)
            self.accept()
