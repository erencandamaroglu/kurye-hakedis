"""Program içinden güncelleme: sahte sunucuyla indirme, doğrulama ve app klasörünü değiştirme."""
import functools
import hashlib
import http.server
import io
import json
import threading
import zipfile
from unittest import mock

import surum
from araclar import guncelleme
from testler import Taban


class _Sunucu(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


class GuncellemeTesti(Taban):
    def setUp(self):
        super().setUp()
        self.app, self.sunucu = self.klasor / "app", self.klasor / "sunucu"
        self.app.mkdir()
        self.sunucu.mkdir()
        (self.app / "main.py").write_text("eski = 1\n", "utf-8")
        sunucu = http.server.ThreadingHTTPServer(
            ("127.0.0.1", 0), functools.partial(_Sunucu, directory=str(self.sunucu)))
        threading.Thread(target=sunucu.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()
        self.addCleanup(sunucu.server_close)
        self.addCleanup(sunucu.shutdown)
        for hedef, degerler in ((guncelleme, dict(APP=self.app, GECICI=self.klasor / "_guncelleme",
                                                  ADRES=f"http://127.0.0.1:{sunucu.server_port}/")),
                                (surum, dict(SURUM="1.2.0.0"))):
            yama = mock.patch.multiple(hedef, **degerler)
            yama.start()
            self.addCleanup(yama.stop)

    def yayinla(self, no, dosyalar=None, **degisen):
        bellek = io.BytesIO()
        with zipfile.ZipFile(bellek, "w") as paket:
            for ad, icerik in (dosyalar or {"app/main.py": "yeni = 1\n"}).items():
                paket.writestr(ad, icerik)
        (self.sunucu / "app.zip").write_bytes(bellek.getvalue())
        bilgi = {"surum": no, "paket": 1, "gecmis": [], "sha256": hashlib.sha256(bellek.getvalue()).hexdigest()}
        (self.sunucu / "surum.json").write_text(json.dumps(bilgi | degisen), "utf-8")

    def hataBekle(self, metin, islev):
        with self.assertRaisesRegex(guncelleme.GuncellemeHatasi, metin):
            islev()
        self.assertEqual((self.app / "main.py").read_text("utf-8"), "eski = 1\n")

    def testSurumKarsilastirma(self):
        for no, yeniMi in (("1.2.0.0", False), ("1.2", False), ("1.1.9.9", False), ("1.2.0.1", True), ("1.10.0.0", True)):
            self.yayinla(no)
            self.assertEqual(guncelleme.denetle() is not None, yeniMi, no)

    def testAtlananSurumlerinYenilikleriGorunur(self):
        kayit = lambda no, detay: {"surum": no, "tarih": "2026-01-01", "baslik": "Başlık", "detay": detay}
        self.yayinla("1.4.0.0", gecmis=[kayit("1.4.0.0", "dört"), kayit("1.3.0.0", ""), kayit("1.2.0.0", "eski")])
        self.assertEqual(guncelleme.denetle()["yenilikler"], "• dört\n• Başlık")

    def testGuncelle(self):
        self.yayinla("1.3.0.0")
        guncelleme.hazirla(guncelleme.denetle())
        guncelleme.uygula()
        self.assertEqual((self.app / "main.py").read_text("utf-8"), "yeni = 1\n")
        self.assertFalse(guncelleme.GECICI.exists())

    def testHatalardaProgramDegismez(self):
        hazirla = lambda: guncelleme.hazirla(guncelleme.denetle())
        self.yayinla("1.3.0.0", sha256="0" * 64)
        self.hataBekle("doğrulanamadı", hazirla)
        self.yayinla("1.3.0.0", {"app/main.py": "x = 1", "app/../../kotu.py": "x = 1"})
        self.hataBekle("beklenenden farklı", hazirla)
        self.yayinla("1.3.0.0", {"app/main.py": "def ("})
        self.hataBekle("bozuk", hazirla)
        self.yayinla("sürüm")
        self.hataBekle("okunamadı", guncelleme.denetle)
        (self.sunucu / "surum.json").unlink()
        self.hataBekle("ulaşılamadı", guncelleme.denetle)
        self.yayinla("1.3.0.0")
        hazirla()
        with mock.patch.object(guncelleme.os, "replace", side_effect=PermissionError("kilitli")):
            self.hataBekle("değiştirilemedi", guncelleme.uygula)
