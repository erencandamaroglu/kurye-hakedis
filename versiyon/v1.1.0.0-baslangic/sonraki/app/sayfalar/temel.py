"""Sekmelerin ortak iskeleti."""
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget


class TemelSayfa(QWidget):
    baslik = ""

    def __init__(self, anaPencere):
        super().__init__()
        self.anaPencere = anaPencere
        self.duzen = QVBoxLayout(self)
        self.duzen.setContentsMargins(18, 14, 18, 14)
        self.duzen.setSpacing(10)
        self.ustSatir = QHBoxLayout()
        self.ustSatir.setSpacing(8)
        baslikEtiketi = QLabel(self.baslik)
        baslikEtiketi.setObjectName("sayfaBaslik")
        self.ustSatir.addWidget(baslikEtiketi)
        self.ustSatir.addSpacing(14)
        self.duzen.addLayout(self.ustSatir)

    @staticmethod
    def buton(yazi, tiklaninca, birincil=False, ipucu=None):
        btn = QPushButton(yazi)
        if birincil:
            btn.setObjectName("birincil")
        if ipucu:
            btn.setToolTip(ipucu)
        btn.clicked.connect(lambda _isaret=False: tiklaninca())
        return btn

    @staticmethod
    def ipucuEtiketi(metin):
        etiket = QLabel(metin)
        etiket.setObjectName("ipucu")
        etiket.setWordWrap(True)
        return etiket

    def yenile(self):
        """Sekme her gösterildiğinde çağrılır."""

    def ayrilabilirMi(self):
        """Kaydedilmemiş değişiklik varsa sorar; sekmeden çıkılabilirse True döner."""
        return True
