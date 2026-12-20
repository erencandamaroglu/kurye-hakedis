"""Hakediş, bakiye ve yedekleme kuralları."""
import sqlite3

from testler import Taban, db


class VeritabaniTesti(Taban):
    def gun(self, personelId, tarih, saat=0, km=0, ek=0, odenen=0):
        return db.gunKaydet(None, personelId, tarih, "calisti", saat, km, ek, odenen, "")

    def testUcretDegisinceEskiGunlerEskiUcretleKalir(self):
        p = self.personelEkle(saatlik=100, kmUcret=5)
        db.tarifeKaydet(None, p, "2026-03-10", 150, 6)
        self.gun(p, "2026-03-09", saat=8, km=10, ek=50, odenen=200)      # 800 + 50 + 50 − 200
        self.gun(p, "2026-03-10", saat=8, km=10)                         # 1200 + 60
        self.assertAlmostEqual(db.bakiye(p), 700 + 1260)
        self.assertAlmostEqual(db.bakiye(p, oncesi="2026-03-10"), 700)

    def testHareketTurlerininBakiyeyeEtkisi(self):
        for tur, tutar, beklenen in (("odeme", 10, -10), ("avans", 10, -10), ("kesinti", 10, -10), ("prim", 10, 10),
                                     ("devir", 10, 10), ("devir", -10, -10)):
            with self.subTest(tur=tur, tutar=tutar):
                p = self.personelEkle()
                db.hareketKaydet(None, p, "2026-03-01", tur, tutar, "")
                self.assertAlmostEqual(db.bakiye(p), beklenen)
                alacak, borc = db.hareketEtki(tur, tutar)                # ekran önizlemesi görünümle aynı olmalı
                self.assertAlmostEqual(alacak - borc, beklenen)

    def testAyniGunIkinciKayitUzerineYazar(self):
        p = self.personelEkle()
        self.gun(p, "2026-03-01", saat=5)
        self.gun(p, "2026-03-01", saat=8)
        self.assertEqual(db.tekDeger("SELECT COUNT(*) FROM gunler"), 1)
        self.assertAlmostEqual(db.bakiye(p), 800)

    def testHataliIslemGeriAlinir(self):
        with self.assertRaises(sqlite3.IntegrityError), db.islem():
            self.personelEkle()
            db.yaz("INSERT INTO personel(ad) VALUES(NULL)")
        self.assertEqual(db.personeller(), [])

    def testYedekVeGeriYukleme(self):
        p = self.personelEkle("Çağrı")
        yedek = db.yedekle("deneme")
        db.personelSil(p)
        db.geriYukle(yedek)
        self.assertEqual([s["ad"] for s in db.personeller()], ["Çağrı"])
        self.assertTrue(list(db.YEDEK_KLASORU.glob("*geri-yukleme-oncesi.db")))
        sahte = self.klasor / "sahte.db"
        sahte.write_text("veritabanı değil", "utf-8")
        with self.assertRaises(ValueError):
            db.geriYukle(sahte)

    def testTurkceSiralama(self):
        for ad in ("Zeki", "Çağla", "Can", "İpek", "Işıl"):
            self.personelEkle(ad)
        self.assertEqual([s["ad"] for s in db.personeller()], ["Can", "Çağla", "Işıl", "İpek", "Zeki"])
