"""Sürüm geçmişi: kullanıcıyı ilgilendiren değişikliklerin listesi."""
from PyQt6.QtWidgets import QDialog, QPushButton, QTextBrowser, QVBoxLayout

import surum
from araclar.bicim import RENK, htmlKacis, tarihTr


class SurumGecmisi(QDialog):
    def __init__(self, ebeveyn):
        super().__init__(ebeveyn)
        self.setWindowTitle(f"Sürüm geçmişi — {surum.SURUM}")
        self.resize(560, 420)
        duzen = QVBoxLayout(self)
        duzen.setContentsMargins(18, 16, 18, 14)
        self.metin = QTextBrowser()
        self.metin.setHtml("".join(
            f"<p><b>{htmlKacis(kayit['surum'])} — {htmlKacis(kayit['baslik'])}</b> "
            f"<span style='color:{RENK['soluk']}'>{tarihTr(kayit['tarih'])}</span><br>{htmlKacis(kayit['detay'])}</p>"
            for kayit in surum.GECMIS) or "<p>Henüz kayıtlı değişiklik yok.</p>")
        duzen.addWidget(self.metin)
        kapat = QPushButton("Kapat")
        kapat.clicked.connect(self.accept)
        duzen.addWidget(kapat)
