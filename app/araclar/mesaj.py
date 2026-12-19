"""Türkçe butonlu mesaj kutuları."""
from PyQt6.QtWidgets import QMessageBox

ROL = QMessageBox.ButtonRole


def sor(ebeveyn, baslik, metin, evet="Evet", hayir="Vazgeç", tehlikeli=False):
    simge = QMessageBox.Icon.Warning if tehlikeli else QMessageBox.Icon.Question
    kutu = QMessageBox(simge, baslik, metin, parent=ebeveyn)
    evetButonu = kutu.addButton(evet, ROL.AcceptRole)
    hayirButonu = kutu.addButton(hayir, ROL.RejectRole)
    kutu.setDefaultButton(hayirButonu if tehlikeli else evetButonu)
    kutu.exec()
    return kutu.clickedButton() is evetButonu


def secenek(ebeveyn, baslik, metin, secenekler):
    """Birden çok butonlu soru. Seçilen butonun sırasını döner (kapatılırsa son seçenek)."""
    kutu = QMessageBox(QMessageBox.Icon.Question, baslik, metin, parent=ebeveyn)
    butonlar = []
    for sira, yazi in enumerate(secenekler):
        if sira == 0:
            rol = ROL.AcceptRole
        elif sira == len(secenekler) - 1:
            rol = ROL.RejectRole
        else:
            rol = ROL.DestructiveRole
        butonlar.append(kutu.addButton(yazi, rol))
    kutu.setDefaultButton(butonlar[0])
    kutu.setEscapeButton(butonlar[-1])
    kutu.exec()
    tiklanan = kutu.clickedButton()
    return butonlar.index(tiklanan) if tiklanan in butonlar else len(secenekler) - 1


def bilgi(ebeveyn, baslik, metin):
    kutu = QMessageBox(QMessageBox.Icon.Information, baslik, metin, parent=ebeveyn)
    kutu.addButton("Tamam", ROL.AcceptRole)
    kutu.exec()


def hata(ebeveyn, baslik, metin):
    kutu = QMessageBox(QMessageBox.Icon.Critical, baslik, metin, parent=ebeveyn)
    kutu.addButton("Tamam", ROL.AcceptRole)
    kutu.exec()
