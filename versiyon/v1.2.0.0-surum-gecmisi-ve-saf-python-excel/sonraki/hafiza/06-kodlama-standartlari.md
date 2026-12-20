# 06 - Kodlama Standartları

## İsimlendirme

| Öğe | Kural | Örnek |
|---|---|---|
| Değişken, fonksiyon, sütun, ayar | Türkçe + camelCase | `kmUcret`, `tarifeBul` |
| Sınıf | Türkçe + PascalCase | `GunDiyalog` |
| Modül | Türkçe, küçük harf | `surum_gecmisi.py` |
| Sabit | BÜYÜK_HARF | `DURUMLAR` |
| Modül içi yardımcı | `_` öneki | `_indir` |
| Qt metotları | Orijinal | `keyPressEvent` |

## Saf Python

Yeni paket eklemeden önce standart kütüphaneye bak: ağ `urllib`, Excel `araclar/xlsx.py`, zip `zipfile`, özet `hashlib`, veritabanı `sqlite3`. Arayüz için PyQt6 dışında paket yok.

## Tarih ve metin

- Veritabanında ISO metin, ekranda `tarihTr`.
- Türkçe küçük harf `db.trKucuk`, sıralama `db.trAnahtar` (`str.lower()` I/İ harflerinde yanlıştır).

## Test

```bash
python\python.exe -m unittest discover -s testler -t .
```
- `class XTesti(Taban)`: her test geçici klasörde boş veritabanıyla başlar. Gerçek `veri/` klasörüne dokunulmaz.
- Arayüz testleri ekransız (`offscreen`) çalışır. Modal pencere açan `sor`/`bilgi`/`hata` çağrılarını `mock.patch` ile değiştir; yoksa test takılır.
- Hata düzeltmesi, hatayı yakalayan testle birlikte gelir.
- Görünüm değiştiyse ekrana gözle de bak; testler yerleşimi görmez.
