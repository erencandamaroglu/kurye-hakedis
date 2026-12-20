"""Testler gerçek veri/ klasörüne dokunmaz: her test geçici klasörde boş veritabanıyla başlar."""
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ["QT_QPA_PLATFORM"] = "offscreen"
KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "app"))

import veritabani as db  # noqa: E402


class Taban(unittest.TestCase):
    def setUp(self):
        self.klasor = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.klasor, ignore_errors=True)
        veri = self.klasor / "veri"
        yama = mock.patch.multiple(db, KOK=self.klasor, VERI_KLASORU=veri, YEDEK_KLASORU=veri / "yedek",
                                   DB_YOLU=veri / "personel.db")
        yama.start()
        self.addCleanup(yama.stop)
        db.baglan()
        self.addCleanup(db.kapat)

    def personelEkle(self, ad="Örnek Kurye", saatlik=100, kmUcret=5):
        personelId = db.personelKaydet(None, ad, "", "2026-01-01", True, "")
        db.tarifeKaydet(None, personelId, db.ILK_TARIH, saatlik, kmUcret)
        return personelId
