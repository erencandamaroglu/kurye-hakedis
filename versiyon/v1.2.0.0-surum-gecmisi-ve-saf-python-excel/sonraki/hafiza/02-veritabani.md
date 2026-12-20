# 02 - Veritabanı (`app/veritabani.py`)

`veri/personel.db`, SQLite. Modül `import veritabani as db` diye kullanılır.

## Tablolar

| Tablo | Sütunlar | Not |
|---|---|---|
| `personel` | ad, telefon, baslangic, aktif, notlar | İşten ayrılan silinmez, `aktif=0` yapılır |
| `tarife` | personelId, tarih, saatlik, kmUcret | `tarih`'ten itibaren geçerli; `2000-01-01` = başlangıçtan beri |
| `gunler` | personelId, tarih, durum, saat, km, ek, odenen, notlar | (personelId, tarih) tekildir |
| `hareketler` | personelId, tarih, tur, tutar, aciklama | tur: odeme, avans, prim, kesinti, devir |
| `ayarlar` | anahtar, deger | Şu an yalnızca `firmaAdi` |

Tarihler ISO metindir (`2026-12-20`). Personel silinince bağlı kayıtlar da silinir (`ON DELETE CASCADE`).

## Görünümler (her açılışta yeniden kurulur)

- `vGun`: gün + o tarihte geçerli ücret + `hakedis`.
- `vCari`: bütün hareketler `alacak` (bakiyeyi artırır) ve `borc` (azaltır) olarak.

`hareketEtki(tur, tutar)` aynı kuralın Python hâlidir (ekran önizlemesi için). Birini değiştirirsen diğerini de değiştir; `testHareketTurlerininBakiyeyeEtkisi` ikisini karşılaştırır.

## İşlevler

| İhtiyaç | İşlev |
|---|---|
| Okuma | `sorgu`, `tekSatir`, `tekDeger` |
| Yazma | `yaz`; birden çoğu için `with islem():` |
| Bakiye | `bakiye(id, oncesi=None)`, `bakiyeler()`, `gunDisiNet(id, tarih)` |
| Ücret | `tarifeBul(id, tarih)` |
| Yedek | `yedekle(etiket)`, `gunlukYedek()`, `geriYukle(yol)` |

## Sütun ekleme

`SEMA` yalnızca olmayan tabloyu kurar. Dolu veritabanına sütun eklemek için `baglan()` içinde, `executescript(SEMA)`'dan **önce** (görünümler yeni sütunu kullanabilir):

```python
# yeni kurulumda tablo henüz yoktur; onu SEMA kurar
sutunlar = {s["name"] for s in _baglanti.execute("PRAGMA table_info(gunler)")}
if sutunlar and "yeniSutun" not in sutunlar:
    _baglanti.execute("ALTER TABLE gunler ADD COLUMN yeniSutun REAL NOT NULL DEFAULT 0")
```
Sütunu `SEMA`'daki tabloya da ekle. `geriYukle` eski yedeği açtığı için aynı denetim orada da çalışmalı.
