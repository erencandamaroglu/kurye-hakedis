"""Ortak giriş bileşenleri: sayı kutusu, tarih kutusu, dönem/personel seçici, bilgi kartı."""
import datetime as dt

from PyQt6.QtCore import QDate, Qt, QTimer
from PyQt6.QtGui import QKeyEvent
from PyQt6.QtWidgets import QAbstractSpinBox, QComboBox, QDateEdit, QDoubleSpinBox, QFrame, QLabel, QVBoxLayout

import veritabani as db
from araclar.bicim import ayAdi, isoQdate

SAG_HIZA = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter


class SayiKutusu(QDoubleSpinBox):
    """Türkçe sayı girişi. Nokta da virgül gibi ondalık ayırıcı kabul edilir."""

    def __init__(self, ebeveyn=None, ondalik=2, sonek="", eksiOlabilir=False, azami=1e9, odaktaTumunuSec=True):
        super().__init__(ebeveyn)
        self.odaktaTumunuSec = odaktaTumunuSec
        self.setDecimals(ondalik)
        self.setRange(-azami if eksiOlabilir else 0.0, azami)
        # Not: NoButtons + stil sayfası metni gizliyor; oklar stil.py'de 0 genişlikle gizlenir
        self.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.setAlignment(SAG_HIZA)
        self.setGroupSeparatorShown(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        if sonek:
            self.setSuffix(sonek)

    def keyPressEvent(self, olay):
        if olay.text() == ".":
            olay = QKeyEvent(olay.type(), Qt.Key.Key_Comma, olay.modifiers(), ",")
        super().keyPressEvent(olay)

    def wheelEvent(self, olay):
        olay.ignore()  # fare tekerleğiyle yanlışlıkla değer değişmesin

    def focusInEvent(self, olay):
        super().focusInEvent(olay)
        if self.odaktaTumunuSec:
            QTimer.singleShot(0, self.selectAll)


class TarihKutusu(QDateEdit):
    def __init__(self, iso=None, ebeveyn=None):
        super().__init__(ebeveyn)
        self.setCalendarPopup(True)
        self.setDisplayFormat("dd.MM.yyyy")
        self.setDate(isoQdate(iso) if iso else QDate.currentDate())
        self.setMinimumWidth(120)

    def iso(self):
        return self.date().toString("yyyy-MM-dd")

    def isoAyarla(self, iso):
        self.setDate(isoQdate(iso))

    def wheelEvent(self, olay):
        olay.ignore()


class DonemSecici(QComboBox):
    """Ay seçici. Değeri 'YYYY-MM' ya da 'tum'."""

    def __init__(self, tumVarsayilan=False, ebeveyn=None):
        super().__init__(ebeveyn)
        self.tumVarsayilan = tumVarsayilan
        self.setMinimumWidth(150)

    def yenile(self):
        mevcut = self.currentData()
        self.blockSignals(True)
        self.clear()
        for ay in db.donemler():
            self.addItem(ayAdi(ay), ay)
        self.addItem("Tüm zamanlar", "tum")
        if mevcut is None:
            mevcut = "tum" if self.tumVarsayilan else dt.date.today().strftime("%Y-%m")
        sira = self.findData(mevcut)
        self.setCurrentIndex(sira if sira >= 0 else 0)
        self.blockSignals(False)

    def donem(self):
        return self.currentData() or "tum"

    def kosul(self, alan="tarih"):
        """SQL WHERE parçası ve parametreleri."""
        donem = self.donem()
        return ("1=1", ()) if donem == "tum" else (f"substr({alan},1,7)=?", (donem,))

    def aralik(self):
        donem = self.donem()
        return (None, None) if donem == "tum" else (f"{donem}-01", f"{donem}-31")


class PersonelSecici(QComboBox):
    def __init__(self, ebeveyn=None):
        super().__init__(ebeveyn)
        self.setMinimumWidth(200)

    def yenile(self, sadeceAktif=False, tumuSecenegi=False, dahilId=None):
        mevcut = self.currentData() if self.count() else None
        self.blockSignals(True)
        self.clear()
        if tumuSecenegi:
            self.addItem("Tüm personel", None)
        for personel in db.personeller():
            if sadeceAktif and not personel["aktif"] and personel["id"] != dahilId:
                continue
            self.addItem(personel["ad"] + ("" if personel["aktif"] else "  (pasif)"), personel["id"])
        if dahilId is not None:
            mevcut = dahilId
        sira = self.findData(mevcut)
        self.setCurrentIndex(sira if sira >= 0 else 0)
        self.blockSignals(False)

    def secili(self):
        return self.currentData()


class Kart(QFrame):
    """Özet rakamları gösteren kart."""

    def __init__(self, baslik, renk=None, ebeveyn=None):
        super().__init__(ebeveyn)
        self.setObjectName("kart")
        duzen = QVBoxLayout(self)
        duzen.setContentsMargins(14, 10, 14, 10)
        duzen.setSpacing(2)
        self.baslikEtiketi = QLabel(baslik)
        self.baslikEtiketi.setObjectName("kartBaslik")
        self.degerEtiketi = QLabel("–")
        self.degerEtiketi.setObjectName("kartDeger")
        self.altEtiket = QLabel("")
        self.altEtiket.setObjectName("kartAlt")
        self.altEtiket.setWordWrap(True)
        for etiket in (self.baslikEtiketi, self.degerEtiketi, self.altEtiket):
            duzen.addWidget(etiket)
        if renk:
            self.renkAyarla(renk)

    def renkAyarla(self, renk):
        self.degerEtiketi.setStyleSheet(f"color:{renk}")

    def ayarla(self, deger, alt="", renk=None):
        self.degerEtiketi.setText(deger)
        self.altEtiket.setText(alt)
        if renk:
            self.renkAyarla(renk)
