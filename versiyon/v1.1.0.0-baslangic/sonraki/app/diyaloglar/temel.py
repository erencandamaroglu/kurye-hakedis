"""Tüm diyalogların ortak iskeleti: form alanı + Sil / Vazgeç / Kaydet butonları."""
from PyQt6.QtWidgets import QDialog, QFormLayout, QHBoxLayout, QLabel, QPushButton, QVBoxLayout


class TemelDiyalog(QDialog):
    def __init__(self, ebeveyn, baslik, silinebilir=False, genislik=440):
        super().__init__(ebeveyn)
        self.setWindowTitle(baslik)
        self.setMinimumWidth(genislik)
        self.anaDuzen = QVBoxLayout(self)
        self.anaDuzen.setContentsMargins(18, 16, 18, 14)
        self.anaDuzen.setSpacing(10)
        self.form = QFormLayout()
        self.form.setVerticalSpacing(8)
        self.form.setHorizontalSpacing(14)
        self.anaDuzen.addLayout(self.form)

        self.onizleme = QLabel()
        self.onizleme.setObjectName("onizleme")
        self.onizleme.setWordWrap(True)
        self.onizleme.hide()
        self.anaDuzen.addWidget(self.onizleme)

        butonSatiri = QHBoxLayout()
        self.silButonu = QPushButton("Sil")
        self.silButonu.setObjectName("tehlike")
        self.silButonu.setVisible(silinebilir)
        self.silButonu.setAutoDefault(False)
        self.silButonu.clicked.connect(self.sil)
        vazgecButonu = QPushButton("Vazgeç")
        vazgecButonu.setAutoDefault(False)
        vazgecButonu.clicked.connect(self.reject)
        self.kaydetButonu = QPushButton("Kaydet")
        self.kaydetButonu.setObjectName("birincil")
        self.kaydetButonu.setDefault(True)
        self.kaydetButonu.clicked.connect(self.kaydet)
        butonSatiri.addWidget(self.silButonu)
        butonSatiri.addStretch()
        butonSatiri.addWidget(vazgecButonu)
        butonSatiri.addWidget(self.kaydetButonu)
        self.anaDuzen.addLayout(butonSatiri)

    def onizlemeYaz(self, html):
        self.onizleme.setText(html)
        self.onizleme.setVisible(bool(html))

    # alt sınıflar doldurur
    def kaydet(self):
        self.accept()

    def sil(self):
        pass
