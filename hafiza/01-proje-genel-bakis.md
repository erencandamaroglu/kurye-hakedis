# 01 - Proje Genel Bakış

Kuryelerin saatlik ve km ücretini, günlük çalışmasını ve ödemelerini tutan, kişi başı cari bakiye çıkaran ücretsiz Windows programı.

**Teknoloji:** Python 3.11 (gömülü), PyQt6, SQLite (`sqlite3`). Başka çalışma zamanı paketi yok.
**Depo:** https://github.com/erencandamaroglu/kurye-hakedis (herkese açık)

## Klasörler

```
app/
  main.py                giriş noktası: hata kaydı, çeviri, veritabanını açma
  anapencere.py          sekmeler, Güncelle düğmesi, arka plan işi
  veritabani.py          şema, sorgular, bakiye, yedek
  surum.py, surum.json   program sürümü (json'u versiyon.py üretir)
  stil.py                stil sayfası, simge
  sayfalar/              ozet, gunluk, kayitlar, cari, personel, ayarlar
  diyaloglar/            gun, hareket, personel, tarife, surum_gecmisi
  araclar/               bicim, bilesen, tablo, mesaj, aktarim, xlsx, guncelleme
testler/                 unittest
versiyon/                sürüm aracı ve kayıtları
hafiza/                  bu klasör
guncelleme/              Güncelle düğmesinin indirdiği dosyalar (paketle.py üretir)
paketle.py               guncelleme/ üretir (--tam: KuryeHakedis.zip de)
KuryeHakedis.zip         Python'lu hazır paket; Defender engelliyor, README'de önerilmez (bkz. 05)
baslat.bat               programı açar
exe/                     baslat.py (exe girişi), olustur.py (derler ve sınar), KuryeHakedis.spec
KuryeHakedis.exe         tek başına çalışan program (Python ve PyQt6 içinde)
kurulum.bat, guncelle.bat  kaynak dosyalarla kuranlar için
python/                  gömülü Python (GitHub'a gitmez)
veri/                    GERÇEK KAYITLAR (GitHub'a gitmez, dokunma)
```

## Veri nerede?

`db.KOK / "veri"`: `personel.db`, `yedek/`, `hata.log`.

| Açılış | `db.KOK` |
|---|---|
| `baslat.bat` | Program klasörü (kopyalanınca veriler de taşınır; `Program Files`'a konmaz) |
| Exe, yanında `veri/personel.db` var | Exe'nin klasörü |
| Exe tek başına | `%APPDATA%\KuryeHakedis` |

## Bilinen sınırlar

- Tek bilgisayar, tek kullanıcı. Şifre ve yetki yok.
- Tutarlar REAL (ondalıklı sayı) olarak saklanır; kuruşa yuvarlama yalnızca ekranda yapılır.
- Yalnızca TL. Bordro, SGK ve vergi hesabı yok.
- Veritabanı şifreli değildir.
- Yalnızca Windows (`os.startfile`, gömülü Python, `.bat`).
- Kurulum sırasında internet gerekir (`kurulum.bat`); sonrası çevrimdışıdır.
