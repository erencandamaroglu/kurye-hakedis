"""Tek dosyalık exe: kayıtların yeri, çalışacak sürümün seçimi ve güncellemenin exe ile uyumu."""
import ast
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from araclar import guncelleme
from exe import baslat, olustur
from testler import KOK


class ExeTesti(unittest.TestCase):
    def setUp(self):
        self.klasor = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.klasor, ignore_errors=True)

    def appYaz(self, surum):
        app = self.klasor / "app"
        app.mkdir(exist_ok=True)
        (app / "main.py").write_text("", "utf-8")
        (app / "surum.json").write_text(json.dumps({"surum": surum}), "utf-8")
        return app

    def testKayitlarinYeri(self):
        exe, ortam = self.klasor / "KuryeHakedis.exe", {"APPDATA": str(self.klasor / "Roaming")}
        self.assertEqual(baslat.veriKoku(exe, ortam), self.klasor / "Roaming" / "KuryeHakedis")
        (self.klasor / "veri").mkdir()      # içinde kayıt olmayan veri klasörü başka bir programın olabilir
        self.assertEqual(baslat.veriKoku(exe, ortam), self.klasor / "Roaming" / "KuryeHakedis")
        (self.klasor / "veri" / "personel.db").touch()
        self.assertEqual(baslat.veriKoku(exe, ortam), self.klasor)

    def testYalnizcaDahaYeniProgramSecilir(self):
        self.assertIsNone(baslat.programSec(self.klasor, (1, 3, 0, 0)))
        for surum, secilirMi in (("1.2.9.9", False), ("1.3.0.0", False), ("1.3.0.1", True), ("1.10.0.0", True), ("x", False)):
            app = self.appYaz(surum)
            self.assertEqual(baslat.programSec(self.klasor, (1, 3, 0, 0)), app if secilirMi else None, surum)
        (self.appYaz("9.0.0.0") / "main.py").unlink()
        self.assertIsNone(baslat.programSec(self.klasor, (1, 3, 0, 0)))

    def testIlkGuncellemedeAppKlasoruOlusur(self):
        gecici = self.klasor / "_guncelleme"
        (gecici / "app").mkdir(parents=True)
        (gecici / "app" / "main.py").write_text("yeni = 1\n", "utf-8")
        with mock.patch.multiple(guncelleme, APP=self.klasor / "app", GECICI=gecici):
            guncelleme.uygula()
        self.assertEqual((self.klasor / "app" / "main.py").read_text("utf-8"), "yeni = 1\n")
        self.assertFalse(gecici.exists())

    def testProgramExedeOlmayanModulKullanmaz(self):
        """Eksik modül varsa: olustur.py'ye ekle, surum.py → PAKET'i artır, exe'yi yeniden üret."""
        app = KOK / "app"
        izinli = set(olustur.standartKutuphane()) | {"__future__"}
        izinli |= {y.stem for y in app.glob("*.py")} | {y.name for y in app.iterdir() if y.is_dir()}
        for dosya in app.rglob("*.py"):
            for dugum in ast.walk(ast.parse(dosya.read_text("utf-8"))):
                if isinstance(dugum, ast.Import):
                    adlar = [a.name for a in dugum.names]
                elif isinstance(dugum, ast.ImportFrom) and not dugum.level:
                    adlar = [f"PyQt6.{a.name}" for a in dugum.names] if dugum.module == "PyQt6" else [dugum.module]
                else:
                    continue
                for ad in adlar:
                    self.assertTrue(ad in olustur.QT_MODULLERI or ad.split(".")[0] in izinli, f"{dosya.name}: {ad}")
