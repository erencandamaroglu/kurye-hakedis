"""Tablo yardımcıları: salt okunur liste tablosu ve Excel benzeri hızlı giriş tablosu."""
from PyQt6.QtCore import QEvent, Qt, QTimer
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (QAbstractItemDelegate, QAbstractItemView, QComboBox, QHeaderView,
                             QStyledItemDelegate, QTableWidget, QTableWidgetItem)

from araclar.bicim import RENK, sayi
from araclar.bilesen import SayiKutusu

SAG_HIZA = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
SOL_HIZA = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
VERI_ROLU = Qt.ItemDataRole.UserRole
DUZENLEME_ROLU = Qt.ItemDataRole.EditRole
GORUNEN_ROL = Qt.ItemDataRole.DisplayRole
DUZENLENEBILIR = Qt.ItemFlag.ItemIsEditable
ENTER_TUSLARI = (Qt.Key.Key_Return, Qt.Key.Key_Enter)
SILME_TUSLARI = (Qt.Key.Key_Delete, Qt.Key.Key_Backspace)
BITIS_IPUCU = QAbstractItemDelegate.EndEditHint.NoHint


def H(metin="", renk=None, kalin=False, ipucu=None, sagaYasli=None):
    """Tablo hücresi oluşturur."""
    hucre = QTableWidgetItem("" if metin is None else str(metin))
    if renk:
        hucre.setForeground(QColor(renk))
    if kalin:
        yaziTipi = hucre.font()
        yaziTipi.setBold(True)
        hucre.setFont(yaziTipi)
    if ipucu:
        hucre.setToolTip(ipucu)
    if sagaYasli is not None:
        hucre.setTextAlignment(SAG_HIZA if sagaYasli else SOL_HIZA)
    return hucre


def S(hucreler, veri=None, kalin=False, arkaPlan=None, renk=None):
    """Tablo satırı tanımı."""
    return {"hucreler": hucreler, "veri": veri, "kalin": kalin, "arkaPlan": arkaPlan, "renk": renk}


class Tablo(QTableWidget):
    """Salt okunur liste tablosu. İlk hücrenin UserRole verisi satırın kimliğini taşır."""

    def __init__(self, basliklar, sagKolonlar=(), uzayanKolon=None, ebeveyn=None):
        super().__init__(0, len(basliklar), ebeveyn)
        self.sagKolonlar = set(sagKolonlar)
        self.uzayanKolon = uzayanKolon
        self.setHorizontalHeaderLabels(basliklar)
        for kolon in range(len(basliklar)):
            self.horizontalHeaderItem(kolon).setTextAlignment(SAG_HIZA if kolon in self.sagKolonlar else SOL_HIZA)
        self.verticalHeader().setVisible(False)
        self.verticalHeader().setDefaultSectionSize(30)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setAlternatingRowColors(True)
        self.setShowGrid(False)
        self.setWordWrap(False)
        baslikSatiri = self.horizontalHeader()
        baslikSatiri.setHighlightSections(False)
        baslikSatiri.setResizeContentsPrecision(400)
        baslikSatiri.setStretchLastSection(uzayanKolon is None)
        baslikSatiri.setMinimumSectionSize(60)

    def doldur(self, satirlar):
        self.setUpdatesEnabled(False)
        self.setRowCount(0)
        self.setRowCount(len(satirlar))
        for satirNo, satir in enumerate(satirlar):
            for kolon, icerik in enumerate(satir["hucreler"]):
                hucre = icerik if isinstance(icerik, QTableWidgetItem) else H(icerik)
                if kolon in self.sagKolonlar:
                    hucre.setTextAlignment(SAG_HIZA)
                if satir["kalin"]:
                    yaziTipi = hucre.font()
                    yaziTipi.setBold(True)
                    hucre.setFont(yaziTipi)
                if satir["arkaPlan"]:
                    hucre.setBackground(QColor(satir["arkaPlan"]))
                if satir["renk"] and hucre.data(Qt.ItemDataRole.ForegroundRole) is None:
                    hucre.setForeground(QColor(satir["renk"]))
                if kolon == 0 and satir["veri"] is not None:
                    hucre.setData(VERI_ROLU, satir["veri"])
                self.setItem(satirNo, kolon, hucre)
        self.resizeColumnsToContents()
        sonKolon = self.columnCount() - 1
        for kolon in range(self.columnCount()):
            if kolon == sonKolon and self.uzayanKolon is None:
                continue  # son sütun zaten esniyor; genişletmek yatay kaydırma çubuğu çıkarır
            self.setColumnWidth(kolon, self.columnWidth(kolon) + 18)
        if self.uzayanKolon is not None:
            self.horizontalHeader().setSectionResizeMode(self.uzayanKolon, QHeaderView.ResizeMode.Stretch)
        self.setUpdatesEnabled(True)

    def seciliVeri(self):
        satirNo = self.currentRow()
        if satirNo < 0 or not self.selectedItems():
            return None
        hucre = self.item(satirNo, 0)
        return hucre.data(VERI_ROLU) if hucre else None

    def veriSec(self, veri):
        for satirNo in range(self.rowCount()):
            hucre = self.item(satirNo, 0)
            if hucre is not None and hucre.data(VERI_ROLU) == veri:
                self.selectRow(satirNo)
                self.scrollToItem(hucre)
                return True
        return False


# ---------------------------------------------------------------- hızlı giriş tablosu
class GirisDelegate(QStyledItemDelegate):
    """Enter'a basınca değeri kaydedip bir alt satıra geçer."""

    def eventFilter(self, editor, olay):
        if olay.type() == QEvent.Type.KeyPress and olay.key() in ENTER_TUSLARI:
            self.commitData.emit(editor)
            self.closeEditor.emit(editor, BITIS_IPUCU)
            tablo = self.parent()
            if isinstance(tablo, GirisTablosu):
                QTimer.singleShot(0, tablo.asagiGec)
            return True
        return super().eventFilter(editor, olay)


class SayiDelegate(GirisDelegate):
    def __init__(self, ebeveyn, ondalik=2):
        super().__init__(ebeveyn)
        self.ondalik = ondalik

    def createEditor(self, ebeveyn, secenekler, indeks):
        # Tablo, yazmaya başlanan tuşu editöre kendisi iletir; gecikmeli "tümünü seç" o tuşu silerdi
        kutu = SayiKutusu(ebeveyn, self.ondalik, odaktaTumunuSec=False)
        kutu.setGroupSeparatorShown(False)
        kutu.setFrame(False)
        return kutu

    def setEditorData(self, editor, indeks):
        try:
            editor.setValue(float(indeks.data(DUZENLEME_ROLU) or 0))
        except (TypeError, ValueError):
            editor.setValue(0)

    def setModelData(self, editor, model, indeks):
        editor.interpretText()
        model.setData(indeks, float(round(editor.value(), self.ondalik)), DUZENLEME_ROLU)

    def displayText(self, deger, yerel):
        try:
            sayiDegeri = float(deger)
        except (TypeError, ValueError):
            return str(deger or "")
        return "" if sayiDegeri == 0 else sayi(sayiDegeri)

    def initStyleOption(self, secenekler, indeks):
        super().initStyleOption(secenekler, indeks)
        secenekler.displayAlignment = SAG_HIZA


class SecimDelegate(GirisDelegate):
    """Kodu UserRole'de, etiketi DisplayRole'de tutan açılır liste."""

    def __init__(self, ebeveyn, secenekSozlugu):
        super().__init__(ebeveyn)
        self.secenekSozlugu = secenekSozlugu

    def createEditor(self, ebeveyn, secenekler, indeks):
        kutu = QComboBox(ebeveyn)
        for kod, etiket in self.secenekSozlugu.items():
            kutu.addItem(etiket, kod)
        kutu.activated.connect(lambda _sira=0, k=kutu: self._bitir(k))
        return kutu

    def _bitir(self, kutu):
        self.commitData.emit(kutu)
        self.closeEditor.emit(kutu, BITIS_IPUCU)

    def setEditorData(self, editor, indeks):
        sira = editor.findData(indeks.data(VERI_ROLU))
        editor.setCurrentIndex(max(sira, 0))

    def setModelData(self, editor, model, indeks):
        model.setData(indeks, editor.currentData(), VERI_ROLU)
        model.setData(indeks, editor.currentText(), GORUNEN_ROL)


class GirisTablosu(QTableWidget):
    """Excel benzeri hızlı giriş: yazmaya başla, Enter alta, Tab sağa, Delete temizler."""

    def __init__(self, basliklar, sayisalKolonlar=(), metinKolonlari=(), ebeveyn=None):
        super().__init__(0, len(basliklar), ebeveyn)
        self.sayisalKolonlar = set(sayisalKolonlar)
        self.metinKolonlari = set(metinKolonlari)
        self.setHorizontalHeaderLabels(basliklar)
        self.verticalHeader().setVisible(False)
        self.verticalHeader().setDefaultSectionSize(32)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectItems)
        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        tetik = QAbstractItemView.EditTrigger
        self.setEditTriggers(tetik.DoubleClicked | tetik.EditKeyPressed | tetik.AnyKeyPressed | tetik.SelectedClicked)
        self.setAlternatingRowColors(True)
        self.setWordWrap(False)
        self.horizontalHeader().setHighlightSections(False)
        self.setTabKeyNavigation(True)

    def asagiGec(self):
        satirNo, kolon = self.currentRow(), self.currentColumn()
        if 0 <= satirNo < self.rowCount() - 1:
            self.setCurrentCell(satirNo + 1, kolon)

    def duzenleniyor(self):
        return self.state() == QAbstractItemView.State.EditingState

    def keyPressEvent(self, olay):
        if not self.duzenleniyor() and olay.key() in ENTER_TUSLARI:
            self.asagiGec()
            return
        if not self.duzenleniyor() and olay.key() in SILME_TUSLARI:
            for hucre in self.selectedItems():
                if not hucre.flags() & DUZENLENEBILIR:
                    continue
                if hucre.column() in self.sayisalKolonlar:
                    hucre.setData(DUZENLEME_ROLU, 0.0)
                elif hucre.column() in self.metinKolonlari:
                    hucre.setText("")
            return
        super().keyPressEvent(olay)


def sabitHucre(metin="", sagaYasli=True):
    """Düzenlenemeyen (hesaplanan) hücre."""
    hucre = QTableWidgetItem(metin)
    hucre.setFlags(hucre.flags() & ~DUZENLENEBILIR)
    hucre.setBackground(QColor(RENK["hesap"]))
    if sagaYasli:
        hucre.setTextAlignment(SAG_HIZA)
    return hucre


def sayiHucre(deger):
    hucre = QTableWidgetItem()
    hucre.setData(DUZENLEME_ROLU, float(deger or 0))
    hucre.setTextAlignment(SAG_HIZA)
    return hucre
