"""versiyon.py aracının geçici bir proje kopyasında uçtan uca testi."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ARAC = Path(__file__).resolve().parents[1] / "versiyon" / "versiyon.py"


class VersiyonTesti(unittest.TestCase):
    def setUp(self):
        self.kok = Path(tempfile.mkdtemp())
        (self.kok / "versiyon").mkdir()
        (self.kok / "app").mkdir()
        shutil.copy(ARAC, self.kok / "versiyon")

    def tearDown(self):
        shutil.rmtree(self.kok, ignore_errors=True)

    def calistir(self, *args, hata=False):
        s = subprocess.run([sys.executable, str(self.kok / "versiyon" / "versiyon.py"), *args],
                           capture_output=True, text=True, encoding="utf-8", cwd=self.kok)
        self.assertEqual(bool(s.returncode), hata, s.stdout + s.stderr)
        return s.stdout + s.stderr

    def yaz(self, ad, icerik):
        (self.kok / ad).write_text(icerik, "utf-8")

    def programSurumu(self):
        return json.loads((self.kok / "app" / "surum.json").read_text("utf-8"))

    def index(self):
        return json.loads((self.kok / "versiyon" / "index.json").read_text("utf-8"))

    def testKaydetGeriVeKlon(self):
        self.yaz("a.py", "1")
        self.calistir("kaydet", "İlk Sürüm", "", "a.py", "--ana")
        self.yaz("a.py", "2")
        self.yaz("b.py", "b")
        self.calistir("kaydet", "İkinci", "", "a.py", "b.py", "--detay", "Kullanıcı notu")
        self.yaz("a.py", "3")
        self.calistir("kaydet", "Üçüncü", "", "a.py", "--modul-guncelle")
        self.assertEqual([v["id"] for v in self.index()["versiyonlar"]], ["v1.0.0.0", "v1.0.0.1", "v1.0.1.0"])
        self.assertEqual(self.index()["versiyonlar"][0]["klasor"], "v1.0.0.0-ilk-surum")
        self.assertTrue(self.index()["versiyonlar"][1]["kullaniciGorunur"])
        self.assertEqual(self.programSurumu()["surum"], "1.0.1.0")
        self.assertEqual([(g["surum"], g["detay"]) for g in self.programSurumu()["gecmis"]], [("1.0.0.1", "Kullanıcı notu")])
        self.assertIn("bulunamadı", self.calistir("kaydet", "Boş", "", "a.py", hata=True))

        # Yeni klon: .ayna yok; yeniden kurulmalı ki değişiklik 'update' sayılsın
        shutil.rmtree(self.kok / "versiyon" / ".ayna")
        self.yaz("a.py", "4")
        self.calistir("kaydet", "Klondan", "", "a.py")
        self.calistir("geri", "v1.0.0.1")
        self.assertEqual(((self.kok / "a.py").read_text(), (self.kok / "b.py").read_text()), ("2", "b"))
        self.calistir("geri", "v1.0.0.0")
        self.assertEqual((self.kok / "a.py").read_text(), "1")
        self.assertFalse((self.kok / "b.py").exists())
        self.assertEqual(self.index()["sonVersiyon"], "v1.0.0.0")
        self.assertEqual(self.programSurumu(), {"surum": "1.0.0.0", "gecmis": []})
        self.assertIn("ilk sürüm", self.calistir("geri-tek", "v1.0.0.0", hata=True))
        self.calistir("geri", "v1.0.0.1", hata=True)            # geri alınmış sürüme dönülemez
        self.yaz("a.py", "5")
        self.calistir("kaydet", "Devam", "", "a.py")
        self.assertEqual(self.index()["sonVersiyon"], "v1.0.1.2")     # numara tekrar kullanılmaz

    def testKisiselVeriVeDisariDosyaReddedilir(self):
        (self.kok / "veri").mkdir()
        self.yaz("veri/personel.db", "kişisel")
        self.yaz("veri/not.txt", "kişisel")
        self.yaz("kopya.db", "kişisel")
        for dosya in ("veri/personel.db", "VERI/not.txt", "app/../veri/not.txt", "kopya.db", "../x.txt"):
            self.calistir("kaydet", "Veri", "", dosya, hata=True)
        self.assertFalse((self.kok / "versiyon" / ".ayna" / "veri").exists())

    @unittest.skipUnless(shutil.which("git"), "git kurulu değil")
    def testGonder(self):
        kimlik = {f"GIT_{rol}_{alan}": "deneme@example.com" for rol in ("AUTHOR", "COMMITTER") for alan in ("NAME", "EMAIL")}
        os.environ.update(kimlik)
        self.addCleanup(lambda: [os.environ.pop(ad) for ad in kimlik])
        git = lambda *a: subprocess.run(["git", *a], cwd=self.kok, check=True, capture_output=True, text=True,
                                        encoding="utf-8").stdout
        git("init", "-q", "-b", "main")
        git("init", "-q", "--bare", "uzak.git")
        git("remote", "add", "origin", str(self.kok / "uzak.git"))
        self.yaz(".gitignore", "uzak.git/\nversiyon/.ayna/\n")
        self.yaz("paketle.py", "open('paket.txt', 'w').write('paket')")
        self.calistir("kaydet", "İlk", "", "paketle.py", "--ana")
        self.calistir("gonder", "--kuru")
        self.assertFalse(self.index()["versiyonlar"][0]["gonderildi"])

        (self.kok / "veri").mkdir()
        self.yaz("veri/personel.db", "kişisel")                 # .gitignore'a yazılmamış olsa bile gitmemeli
        self.assertIn("durduruldu", self.calistir("gonder", hata=True))
        self.assertFalse(self.index()["versiyonlar"][0]["gonderildi"])
        shutil.rmtree(self.kok / "veri")
        self.calistir("gonder")
        self.assertIn("paket.txt", git("--git-dir", "uzak.git", "ls-tree", "-r", "--name-only", "v1.0.0.0"))
        self.calistir("gonder", hata=True)                      # gönderilecek yeni sürüm kalmadı


if __name__ == "__main__":
    unittest.main()
