"""Ekranlar, Excel ve PDF çıktıları ile Güncelle düğmesi (ekransız çalışır)."""
import io
import time
import zipfile
from unittest import mock
from xml.etree import ElementTree

from PyQt6.QtWidgets import QApplication

import anapencere
import surum
from araclar import aktarim, guncelleme, xlsx
from diyaloglar.surum_gecmisi import SurumGecmisi
from testler import Taban, db

AD = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def hucreler(yol):
    """{adres: (değer, biçim)}"""
    with zipfile.ZipFile(yol) as paket:
        kok = ElementTree.fromstring(paket.read("xl/worksheets/sheet1.xml"))
    return {c.get("r"): ("".join(c.itertext()), int(c.get("s"))) for c in kok.iterfind(".//x:c", AD)}


class XlsxTesti(Taban):
    def testOzelKarakterlerVeBicimler(self):
        yol = self.klasor / "a.xlsx"
        xlsx.yaz(yol, "Özet: [A/B]", [[("<Çağrı & \x01Ş>", xlsx.BASLIK)], [("=1+1", 0), (12.5, xlsx.PARA), (None, 0)]],
                 [10, 12, 9], sabitSatir=1)
        self.assertEqual(hucreler(yol), {"A1": ("<Çağrı & Ş>", xlsx.BASLIK), "A2": ("=1+1", 0), "B2": ("12.5", xlsx.PARA)})
        with zipfile.ZipFile(yol) as paket:
            for ad in paket.namelist():
                ElementTree.parse(io.BytesIO(paket.read(ad)))          # bütün parçalar geçerli XML
            self.assertIn('name="Özet AB"', paket.read("xl/workbook.xml").decode())

    def testKolonHarfi(self):
        self.assertEqual([xlsx.kolonHarfi(n) for n in (0, 25, 26, 701, 702)], ["A", "Z", "AA", "ZZ", "AAA"])


class ArayuzTesti(Taban):
    @classmethod
    def setUpClass(cls):
        cls.uygulama = QApplication.instance() or QApplication([])

    def setUp(self):
        super().setUp()
        self.personelId = self.personelEkle("Örnek <Kurye>")
        db.gunKaydet(None, self.personelId, "2026-03-01", "calisti", 8, 10, 0, 100, "")
        self.pencere = anapencere.AnaPencere()
        self.pencere.show()
        self.addCleanup(self.pencere.close)

    def bekle(self, kosul):
        son = time.monotonic() + 20
        while not kosul():
            self.assertLess(time.monotonic(), son, "zaman aşımı")
            self.uygulama.processEvents()
            time.sleep(0.002)

    def testTumSayfalarVeCiktilar(self):
        p = self.pencere
        for sayfa in p.sayfalar:
            p.sekmeler.setCurrentWidget(sayfa)
            self.uygulama.processEvents()
            if hasattr(sayfa, "donemSecici"):
                sayfa.donemSecici.setCurrentIndex(sayfa.donemSecici.findData("tum"))
        kaydet = lambda _e, _b, yol, _f: (str(self.klasor / yol.replace("\\", "/").rpartition("/")[2]), "")
        with mock.patch.object(aktarim.QFileDialog, "getSaveFileName", kaydet), \
                mock.patch.object(aktarim, "dosyaAc"), mock.patch.object(aktarim, "hata") as hata:
            for sayfa in (p.ozet, p.kayitlar, p.cari):
                sayfa.excelaAktar()
            p.cari.yazdir(pdf=True)
        hata.assert_not_called()
        self.assertEqual(hucreler(self.klasor / "ozet-tum.xlsx")["E5"], ("850.0", xlsx.PARA))
        self.assertEqual(hucreler(self.klasor / "kayitlar-tum.xlsx")["C5"][0], "Örnek <Kurye>")
        self.assertTrue(next(self.klasor.glob("cari-*.pdf")).read_bytes().startswith(b"%PDF"))
        self.assertEqual(len(list(self.klasor.glob("*.xlsx"))), 3)

    def testGuncelleDugmesi(self):
        with mock.patch.object(guncelleme, "denetle", return_value=None), mock.patch.object(anapencere, "bilgi") as bilgi:
            self.pencere.guncelleButonu.click()
            self.bekle(lambda: bilgi.called)
            self.assertIn("güncel", bilgi.call_args.args[2])
        hataNesnesi = guncelleme.GuncellemeHatasi("internet yok")
        with mock.patch.object(guncelleme, "denetle", side_effect=hataNesnesi), mock.patch.object(anapencere, "hata") as hata:
            self.pencere.guncelleButonu.click()
            self.bekle(lambda: hata.called)
            self.assertIn("internet yok", hata.call_args.args[2])

    def testSurumGecmisi(self):
        kayit = {"surum": "1.2.0.0", "tarih": "2026-12-20", "baslik": "Yeni <özellik>", "detay": "Açıklama"}
        with mock.patch.object(surum, "GECMIS", [kayit]):
            metin = SurumGecmisi(self.pencere).metin.toPlainText()
        self.assertIn("Yeni <özellik>", metin)
        self.assertIn("20.12.2026", metin)
