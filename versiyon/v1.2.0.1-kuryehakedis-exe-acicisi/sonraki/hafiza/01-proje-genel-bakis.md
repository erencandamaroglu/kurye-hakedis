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
KuryeHakedis.zip         kullanıcıların indirdiği hazır program
baslat.bat               programı açar
exe/                     KuryeHakedis.exe kaynağı ve derleme betiği
KuryeHakedis.exe         baslat.bat'ın exe hâli (GitHub'a gitmez)
kurulum.bat, guncelle.bat  kaynak dosyalarla kuranlar için
python/                  gömülü Python (GitHub'a gitmez)
veri/                    GERÇEK KAYITLAR (GitHub'a gitmez, dokunma)
```

## Veri nerede?

Program klasöründeki `veri/`: `personel.db`, `yedek/`, `hata.log`. Klasör kopyalanınca veriler de taşınır. Program bu yüzden `Program Files` gibi korumalı bir yere konmaz.

## Bilinen sınırlar

- Tek bilgisayar, tek kullanıcı. Şifre ve yetki yok.
- Tutarlar REAL (ondalıklı sayı) olarak saklanır; kuruşa yuvarlama yalnızca ekranda yapılır.
- Yalnızca TL. Bordro, SGK ve vergi hesabı yok.
- Veritabanı şifreli değildir.
- Yalnızca Windows (`os.startfile`, gömülü Python, `.bat`).
- `KuryeHakedis.zip` içindeki program eski sürümdür; ilk açılışta Güncelle düğmesine basılmalıdır (neden: 05).
