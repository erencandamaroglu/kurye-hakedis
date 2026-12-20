# 03 - Arayüz

## Ortak bileşenler (`app/araclar`)

| İhtiyaç | Bileşen |
|---|---|
| Liste tablosu | `Tablo(basliklar, sagKolonlar, uzayanKolon)` → `doldur([S([H(...), ...], veri=id)])`, `seciliVeri()`, `veriSec(id)` |
| Excel gibi giriş | `GirisTablosu` + `SayiDelegate` / `SecimDelegate` / `GirisDelegate` |
| Form penceresi | `TemelDiyalog` → `self.form.addRow`, `onizlemeYaz`, `kaydet()` ve `sil()` yazılır |
| Sayı, tarih | `SayiKutusu(ondalik, sonek)`, `TarihKutusu()` → `iso()` |
| Dönem, personel | `DonemSecici()` → `kosul()`, `aralik()`; `PersonelSecici()` → `secili()` |
| Özet rakamı | `Kart(baslik, renk)` → `ayarla(deger, alt)` |
| İleti, onay | `bilgi`, `hata`, `sor(..., evet=, tehlikeli=)`, `secenek` |
| Biçim | `tl`, `sayi`, `tarihTr`, `bakiyeMetni`, `bakiyeRengi`, `RENK`, `htmlKacis` |
| Excel | `excelAktar(self, dosyaAdi, baslik, basliklar, satirlar, paraKolonlari)` |
| Yazdırma, PDF | `belgeYazdir(self, html, pdfDosyaAdi=None)` |
| Ağ işi | `anaPencere.arkaPlanda(butonYazisi, islev, devam)` |

## Yeni sekme ekleme

1. `sayfalar/yeni.py` içinde `class YeniSayfasi(TemelSayfa)`; `baslik` ver, `yenile()` yaz.
2. `anapencere.py` içinde oluştur ve `self.sayfalar` listesine ekle.
3. `testTumSayfalarVeCiktilar` yeni sekmeyi kendiliğinden açar.

## Excel (`xlsx.py`)

xlsx dosyası saf Python ile yazılır (zip + XML). Hücreler `(değer, biçim)` ikilisidir: `NORMAL, BASLIK, SUTUN, SUTUN_SAG, PARA`. Yeni biçim için `_STILLER` → `cellXfs` sonuna satır ekle, `count`'u artır, sabiti ekle. Metinler `inlineStr` yazıldığı için `=` ile başlayan not formül olarak çalışmaz.

## Tuzaklar

- **Düğme bağlama:** `TemelSayfa.buton` kullan; `clicked.connect(self.x)` ilk parametreye `False` gönderir.
- **`SayiKutusu`:** `NoButtons` ile stil sayfası metni gizliyor; oklar `stil.py`'de 0 genişlikle saklanır.
- **Tablo editörü:** `odaktaTumunuSec=False` kalmalı, yoksa yazılan ilk tuş silinir.
- **Kaydedilmemiş değişiklik:** Günlük Giriş'te sekme, tarih, kapanış ve güncelleme `ayrilabilirMi()` sorar.
- **Koyu Windows teması:** Program her zaman açık temadır (`acikPalet`).
