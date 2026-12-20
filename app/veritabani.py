"""Veritabanı katmanı (SQLite).

Tüm veriler KOK/veri/personel.db dosyasında durur. KOK, klasörle kurulumda programın kendi klasörüdür;
klasör başka bilgisayara kopyalanınca veriler de birlikte gider. Tek dosyalık exe'de exe/baslat.py belirler.
"""
import datetime as dt
import os
import sqlite3
import sys
from contextlib import contextmanager
from pathlib import Path

EXE_MI = getattr(sys, "frozen", False)
# exe'de __file__ kapanışta silinen geçici klasörü gösterir; kalıcı yeri başlatıcı bildirir
KOK = Path(os.environ["KURYE_KOK"]) if EXE_MI else Path(__file__).resolve().parent.parent
VERI_KLASORU = KOK / "veri"
YEDEK_KLASORU = VERI_KLASORU / "yedek"
DB_YOLU = VERI_KLASORU / "personel.db"
YEDEK_SAKLA = 90                  # otomatik günlük yedeklerden en son kaç tanesi saklansın
ILK_TARIH = "2000-01-01"          # "başlangıçtan beri geçerli" tarife tarihi

DURUMLAR = {"calisti": "Çalıştı", "izin": "İzin", "raporlu": "Raporlu", "gelmedi": "Gelmedi"}

TURLER = {
    "odeme": "Ödeme",
    "avans": "Avans",
    "prim": "Prim / Ek hakediş",
    "kesinti": "Kesinti",
    "devir": "Devir (açılış bakiyesi)",
}

SEMA = """
CREATE TABLE IF NOT EXISTS personel(
  id INTEGER PRIMARY KEY,
  ad TEXT NOT NULL,
  telefon TEXT NOT NULL DEFAULT '',
  baslangic TEXT,
  aktif INTEGER NOT NULL DEFAULT 1,
  notlar TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS tarife(
  id INTEGER PRIMARY KEY,
  personelId INTEGER NOT NULL REFERENCES personel(id) ON DELETE CASCADE,
  tarih TEXT NOT NULL,
  saatlik REAL NOT NULL DEFAULT 0,
  kmUcret REAL NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS gunler(
  id INTEGER PRIMARY KEY,
  personelId INTEGER NOT NULL REFERENCES personel(id) ON DELETE CASCADE,
  tarih TEXT NOT NULL,
  durum TEXT NOT NULL DEFAULT 'calisti',
  saat REAL NOT NULL DEFAULT 0,
  km REAL NOT NULL DEFAULT 0,
  ek REAL NOT NULL DEFAULT 0,
  odenen REAL NOT NULL DEFAULT 0,
  notlar TEXT NOT NULL DEFAULT '',
  UNIQUE(personelId, tarih)
);
CREATE TABLE IF NOT EXISTS hareketler(
  id INTEGER PRIMARY KEY,
  personelId INTEGER NOT NULL REFERENCES personel(id) ON DELETE CASCADE,
  tarih TEXT NOT NULL,
  tur TEXT NOT NULL,
  tutar REAL NOT NULL,
  aciklama TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS ayarlar(anahtar TEXT PRIMARY KEY, deger TEXT);
CREATE INDEX IF NOT EXISTS ixGunlerTarih ON gunler(tarih);
CREATE INDEX IF NOT EXISTS ixHareket ON hareketler(personelId, tarih);
CREATE INDEX IF NOT EXISTS ixTarife ON tarife(personelId, tarih);

-- Her günün hesaplanmış hali: o tarihte geçerli tarife ile hakediş
DROP VIEW IF EXISTS vCari;
DROP VIEW IF EXISTS vGun;
CREATE VIEW vGun AS
SELECT x.*,
  x.saat * x.saatlik                            AS saatTutar,
  x.km * x.kmUcret                              AS kmTutar,
  x.saat * x.saatlik + x.km * x.kmUcret + x.ek  AS hakedis
FROM (
  SELECT g.*, p.ad AS ad,
    IFNULL((SELECT t.saatlik FROM tarife t WHERE t.personelId=g.personelId AND t.tarih<=g.tarih
            ORDER BY t.tarih DESC, t.id DESC LIMIT 1), 0) AS saatlik,
    IFNULL((SELECT t.kmUcret FROM tarife t WHERE t.personelId=g.personelId AND t.tarih<=g.tarih
            ORDER BY t.tarih DESC, t.id DESC LIMIT 1), 0) AS kmUcret
  FROM gunler g JOIN personel p ON p.id = g.personelId
) x;

-- Cari: alacak = personelin hak ettiği (bakiyeyi artırır), borc = ona ödenen (bakiyeyi azaltır)
CREATE VIEW vCari AS
SELECT personelId, tarih, 'gun' AS kaynak, id AS kaynakId, 'gun' AS tur,
       hakedis AS alacak, odenen AS borc
FROM vGun
UNION ALL
SELECT personelId, tarih, 'hareket', id, tur,
       CASE WHEN tur='prim' THEN tutar WHEN tur='devir' AND tutar>0 THEN tutar ELSE 0 END,
       CASE WHEN tur IN ('odeme','avans','kesinti') THEN tutar WHEN tur='devir' AND tutar<0 THEN -tutar ELSE 0 END
FROM hareketler;
"""

_baglanti: sqlite3.Connection | None = None
_topluIslem = False


# ------------------------------------------------------------------ temel
def baglan():
    global _baglanti
    VERI_KLASORU.mkdir(parents=True, exist_ok=True)
    YEDEK_KLASORU.mkdir(exist_ok=True)
    _baglanti = sqlite3.connect(DB_YOLU)
    _baglanti.row_factory = sqlite3.Row
    _baglanti.execute("PRAGMA foreign_keys=ON")
    _baglanti.executescript(SEMA)
    _baglanti.commit()


def kapat():
    global _baglanti
    if _baglanti is not None:
        _baglanti.close()
        _baglanti = None


def sorgu(sql, parametreler=()):
    return _baglanti.execute(sql, parametreler).fetchall()


def tekSatir(sql, parametreler=()):
    return _baglanti.execute(sql, parametreler).fetchone()


def tekDeger(sql, parametreler=(), varsayilan=0):
    satir = _baglanti.execute(sql, parametreler).fetchone()
    return satir[0] if satir is not None and satir[0] is not None else varsayilan


def yaz(sql, parametreler=()):
    imlec = _baglanti.execute(sql, parametreler)
    if not _topluIslem:
        _baglanti.commit()
    return imlec.lastrowid


@contextmanager
def islem():
    """Birden çok yazmayı tek seferde (ya hep ya hiç) kaydeder."""
    global _topluIslem
    _topluIslem = True
    try:
        yield
        _baglanti.commit()
    except Exception:
        _baglanti.rollback()
        raise
    finally:
        _topluIslem = False


# ------------------------------------------------------------------ Türkçe sıralama
_ALFABE = "abcçdefgğhıijklmnoöprsştuüvyz"
_SIRA = {harf: i for i, harf in enumerate(_ALFABE)}
_SIRA[" "] = -1


def trKucuk(metin):
    return (metin or "").replace("I", "ı").replace("İ", "i").lower()


def trAnahtar(metin):
    return [_SIRA.get(harf, 100 + ord(harf)) for harf in trKucuk(metin)]


# ------------------------------------------------------------------ ayarlar
def ayarAl(anahtar, varsayilan=""):
    satir = tekSatir("SELECT deger FROM ayarlar WHERE anahtar=?", (anahtar,))
    return satir["deger"] if satir else varsayilan


def ayarYaz(anahtar, deger):
    yaz("INSERT OR REPLACE INTO ayarlar(anahtar, deger) VALUES(?,?)", (anahtar, str(deger)))


# ------------------------------------------------------------------ personel
def personeller(sadeceAktif=False):
    satirlar = sorgu("SELECT * FROM personel" + (" WHERE aktif=1" if sadeceAktif else ""))
    return sorted(satirlar, key=lambda s: (0 if s["aktif"] else 1, trAnahtar(s["ad"])))


def personelAl(personelId):
    return tekSatir("SELECT * FROM personel WHERE id=?", (personelId,))


def personelKaydet(personelId, ad, telefon, baslangic, aktif, notlar):
    if personelId:
        yaz("UPDATE personel SET ad=?, telefon=?, baslangic=?, aktif=?, notlar=? WHERE id=?",
            (ad, telefon, baslangic, 1 if aktif else 0, notlar, personelId))
        return personelId
    return yaz("INSERT INTO personel(ad, telefon, baslangic, aktif, notlar) VALUES(?,?,?,?,?)",
               (ad, telefon, baslangic, 1 if aktif else 0, notlar))


def personelAktiflik(personelId, aktif):
    yaz("UPDATE personel SET aktif=? WHERE id=?", (1 if aktif else 0, personelId))


def personelKayitSayisi(personelId):
    return (tekDeger("SELECT COUNT(*) FROM gunler WHERE personelId=?", (personelId,)),
            tekDeger("SELECT COUNT(*) FROM hareketler WHERE personelId=?", (personelId,)))


def personelSil(personelId):
    yaz("DELETE FROM personel WHERE id=?", (personelId,))


# ------------------------------------------------------------------ ücret tarifesi
def tarifeler(personelId):
    return sorgu("SELECT * FROM tarife WHERE personelId=? ORDER BY tarih DESC, id DESC", (personelId,))


def tarifeAl(tarifeId):
    return tekSatir("SELECT * FROM tarife WHERE id=?", (tarifeId,))


def tarifeBul(personelId, tarih):
    """O tarihte geçerli tarife (yoksa None)."""
    return tekSatir("SELECT * FROM tarife WHERE personelId=? AND tarih<=? ORDER BY tarih DESC, id DESC LIMIT 1",
                    (personelId, tarih))


def tarifeKaydet(tarifeId, personelId, tarih, saatlik, kmUcret):
    if tarifeId:
        yaz("UPDATE tarife SET tarih=?, saatlik=?, kmUcret=? WHERE id=?", (tarih, saatlik, kmUcret, tarifeId))
        return tarifeId
    return yaz("INSERT INTO tarife(personelId, tarih, saatlik, kmUcret) VALUES(?,?,?,?)",
               (personelId, tarih, saatlik, kmUcret))


def tarifeSil(tarifeId):
    yaz("DELETE FROM tarife WHERE id=?", (tarifeId,))


# ------------------------------------------------------------------ günlük kayıtlar
def gunAl(gunId):
    return tekSatir("SELECT * FROM vGun WHERE id=?", (gunId,))


def gunBul(personelId, tarih):
    return tekSatir("SELECT * FROM gunler WHERE personelId=? AND tarih=?", (personelId, tarih))


def gunKaydet(gunId, personelId, tarih, durum, saat, km, ek, odenen, notlar):
    degerler = (personelId, tarih, durum, saat, km, ek, odenen, notlar)
    if gunId:
        yaz("UPDATE gunler SET personelId=?, tarih=?, durum=?, saat=?, km=?, ek=?, odenen=?, notlar=? WHERE id=?",
            degerler + (gunId,))
        return gunId
    return yaz("""INSERT INTO gunler(personelId, tarih, durum, saat, km, ek, odenen, notlar) VALUES(?,?,?,?,?,?,?,?)
                  ON CONFLICT(personelId, tarih) DO UPDATE SET durum=excluded.durum, saat=excluded.saat,
                  km=excluded.km, ek=excluded.ek, odenen=excluded.odenen, notlar=excluded.notlar""", degerler)


def gunSil(gunId):
    yaz("DELETE FROM gunler WHERE id=?", (gunId,))


# ------------------------------------------------------------------ cari hareketler
def hareketAl(hareketId):
    return tekSatir("SELECT * FROM hareketler WHERE id=?", (hareketId,))


def hareketKaydet(hareketId, personelId, tarih, tur, tutar, aciklama):
    if hareketId:
        yaz("UPDATE hareketler SET personelId=?, tarih=?, tur=?, tutar=?, aciklama=? WHERE id=?",
            (personelId, tarih, tur, tutar, aciklama, hareketId))
        return hareketId
    return yaz("INSERT INTO hareketler(personelId, tarih, tur, tutar, aciklama) VALUES(?,?,?,?,?)",
               (personelId, tarih, tur, tutar, aciklama))


def hareketSil(hareketId):
    yaz("DELETE FROM hareketler WHERE id=?", (hareketId,))


def hareketEtki(tur, tutar):
    """(alacak, borc) — vCari görünümüyle aynı kural."""
    if tur == "prim":
        return tutar, 0.0
    if tur == "devir":
        return (tutar, 0.0) if tutar > 0 else (0.0, -tutar)
    return 0.0, tutar


# ------------------------------------------------------------------ bakiye
def bakiye(personelId, oncesi=None):
    """Personelin bakiyesi. + ise personele ödenecek, − ise fazla ödenmiş.
    oncesi verilirse o tarihten ÖNCEKİ kayıtlar (devreden bakiye)."""
    if oncesi:
        return tekDeger("SELECT SUM(alacak - borc) FROM vCari WHERE personelId=? AND tarih<?",
                        (personelId, oncesi), 0.0)
    return tekDeger("SELECT SUM(alacak - borc) FROM vCari WHERE personelId=?", (personelId,), 0.0)


def bakiyeler():
    return {s[0]: s[1] or 0.0 for s in sorgu("SELECT personelId, SUM(alacak - borc) FROM vCari GROUP BY personelId")}


def gunDisiNet(personelId, tarih):
    """O tarihteki ödeme/avans/prim gibi hareketlerin bakiyeye net etkisi."""
    return tekDeger("SELECT SUM(alacak - borc) FROM vCari WHERE personelId=? AND tarih=? AND kaynak='hareket'",
                    (personelId, tarih), 0.0)


def donemler():
    aylar = {s[0] for s in sorgu("SELECT DISTINCT substr(tarih,1,7) FROM gunler "
                                 "UNION SELECT DISTINCT substr(tarih,1,7) FROM hareketler")}
    aylar.add(dt.date.today().strftime("%Y-%m"))
    return sorted(aylar, reverse=True)


# ------------------------------------------------------------------ yedekleme
def yedekle(etiket=""):
    YEDEK_KLASORU.mkdir(parents=True, exist_ok=True)
    dosyaAdi = f"personel-{dt.datetime.now():%Y-%m-%d_%H%M%S}{'-' + etiket if etiket else ''}.db"
    hedefYol = YEDEK_KLASORU / dosyaAdi
    hedef = sqlite3.connect(hedefYol)
    try:
        _baglanti.backup(hedef)
    finally:
        hedef.close()
    return hedefYol


def gunlukYedek():
    """Günün ilk açılışında otomatik yedek alır; eski otomatik yedekleri temizler."""
    bugunOnEki = f"personel-{dt.date.today():%Y-%m-%d}"
    if any(y.name.startswith(bugunOnEki) for y in YEDEK_KLASORU.glob("*.db")):
        return None
    if tekDeger("SELECT COUNT(*) FROM personel") == 0:
        return None
    yol = yedekle("otomatik")
    for eskiYedek in sorted(YEDEK_KLASORU.glob("*-otomatik.db"))[:-YEDEK_SAKLA]:
        try:
            eskiYedek.unlink()
        except OSError:
            pass
    return yol


def yedekler():
    return sorted(YEDEK_KLASORU.glob("*.db"), reverse=True)


def geriYukle(yol):
    """Seçilen yedeği mevcut verinin yerine koyar (önce mevcut veriyi yedekler)."""
    kaynak = sqlite3.connect(Path(yol))
    try:
        kaynak.execute("SELECT COUNT(*) FROM personel").fetchone()
        kaynak.execute("SELECT personelId FROM gunler LIMIT 1").fetchone()
    except sqlite3.DatabaseError as hataNesnesi:
        kaynak.close()
        raise ValueError("Seçilen dosya bu programın yedeği değil.") from hataNesnesi
    yedekle("geri-yukleme-oncesi")
    try:
        kaynak.backup(_baglanti)
    finally:
        kaynak.close()
    _baglanti.execute("PRAGMA foreign_keys=ON")
    _baglanti.executescript(SEMA)
    _baglanti.commit()
