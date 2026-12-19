"""Görünüm: renk paleti, stil sayfası ve program simgesi."""
from pathlib import Path

from PyQt6.QtCore import QRect, Qt
from PyQt6.QtGui import QColor, QFont, QIcon, QPainter, QPalette, QPixmap

STIL = """
QMainWindow, QWidget#kok { background: #f4f5f2; }
QTabWidget::pane { border: 0; border-top: 1px solid #e3e6e1; }
QTabBar::tab { padding: 10px 18px; background: transparent; color: #6b736f; font-weight: 600;
               border: 0; border-bottom: 2px solid transparent; margin-right: 2px; }
QTabBar::tab:selected { color: #1b1f1d; border-bottom: 2px solid #1b1f1d; }
QTabBar::tab:hover:!selected { color: #1b1f1d; }

QLabel#sayfaBaslik { font-size: 16pt; font-weight: 700; color: #1b1f1d; }
QLabel#altBaslik { font-size: 13pt; font-weight: 700; color: #1b1f1d; }
QLabel#ipucu { color: #7a827e; }
QLabel#toplamSatiri { padding: 8px 12px; background: #ffffff; border: 1px solid #e3e6e1; border-radius: 8px; }
QLabel#onizleme { padding: 10px 12px; background: #eef1ec; border-radius: 8px; color: #1b1f1d; }

QFrame#kart { background: #ffffff; border: 1px solid #e3e6e1; border-radius: 10px; }
QLabel#kartBaslik { color: #6b736f; font-size: 9pt; }
QLabel#kartDeger { font-size: 18pt; font-weight: 700; }
QLabel#kartAlt { color: #7a827e; font-size: 9pt; }

QTableWidget { background: #ffffff; alternate-background-color: #fafbf9; border: 1px solid #e3e6e1;
               border-radius: 8px; gridline-color: #eceee9; selection-background-color: #dbe6fb;
               selection-color: #1b1f1d; }
QHeaderView::section { background: #ffffff; color: #6b736f; font-weight: 600; border: 0;
                       border-bottom: 1px solid #e3e6e1; padding: 6px 8px; }

QPushButton { background: #ffffff; border: 1px solid #d3d8d1; border-radius: 7px; padding: 6px 14px;
              font-weight: 600; color: #1b1f1d; }
QPushButton:hover { background: #eef0ec; }
QPushButton:pressed { background: #e2e6e0; }
QPushButton#birincil { background: #1b1f1d; color: #ffffff; border-color: #1b1f1d; }
QPushButton#birincil:hover { background: #333a36; }
QPushButton#tehlike { color: #c4532f; }

QLineEdit, QDoubleSpinBox { background: #ffffff; border: 1px solid #d3d8d1; border-radius: 6px; padding: 5px 8px; }
QLineEdit:focus, QDoubleSpinBox:focus { border-color: #2456c7; }
QDoubleSpinBox::up-button, QDoubleSpinBox::down-button { width: 0px; border: 0; }
QTableWidget QDoubleSpinBox, QTableWidget QLineEdit { border: 0; border-radius: 0; padding: 0 4px; }

QGroupBox { background: #ffffff; border: 1px solid #e3e6e1; border-radius: 10px; margin-top: 16px;
            padding: 16px 12px 12px 12px; font-weight: 600; }
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 4px; color: #1b1f1d; }
QGroupBox QLabel { font-weight: 400; }
QStatusBar { color: #6b736f; }
QSplitter::handle { background: transparent; }
"""


def acikPalet():
    """Windows koyu modda olsa bile açık tema kullanılır (stil sayfası açık renklere göre)."""
    palet = QPalette()
    renkler = {
        QPalette.ColorRole.Window: "#f4f5f2", QPalette.ColorRole.WindowText: "#1b1f1d",
        QPalette.ColorRole.Base: "#ffffff", QPalette.ColorRole.AlternateBase: "#fafbf9",
        QPalette.ColorRole.Text: "#1b1f1d", QPalette.ColorRole.Button: "#ffffff",
        QPalette.ColorRole.ButtonText: "#1b1f1d", QPalette.ColorRole.Highlight: "#2456c7",
        QPalette.ColorRole.HighlightedText: "#ffffff", QPalette.ColorRole.ToolTipBase: "#ffffff",
        QPalette.ColorRole.ToolTipText: "#1b1f1d", QPalette.ColorRole.PlaceholderText: "#9aa39e",
    }
    for rol, renk in renkler.items():
        palet.setColor(rol, QColor(renk))
    return palet


def uygulamaIkonu():
    resim = QPixmap(256, 256)
    resim.fill(Qt.GlobalColor.transparent)
    ressam = QPainter(resim)
    ressam.setRenderHint(QPainter.RenderHint.Antialiasing)
    ressam.setPen(Qt.PenStyle.NoPen)
    ressam.setBrush(QColor("#1f8a5b"))
    ressam.drawRoundedRect(QRect(12, 12, 232, 232), 52, 52)
    ressam.setPen(QColor("#ffffff"))
    yaziTipi = QFont("Segoe UI", 120)
    yaziTipi.setBold(True)
    ressam.setFont(yaziTipi)
    ressam.drawText(resim.rect(), Qt.AlignmentFlag.AlignCenter, "₺")
    ressam.end()
    return resim


def ikonDosyasiHazirla(yol: Path):
    """Masaüstü kısayolu için .ico dosyası (yoksa) oluşturur."""
    if not yol.exists():
        try:
            uygulamaIkonu().scaled(64, 64, Qt.AspectRatioMode.KeepAspectRatio,
                                   Qt.TransformationMode.SmoothTransformation).save(str(yol), "ICO")
        except Exception:  # noqa: BLE001 — simge olmazsa da program çalışır
            pass


def simge():
    return QIcon(uygulamaIkonu())
