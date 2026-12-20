# Kurye Hakediş — Proje Hafızası

Ana indeks. Yeni bir komut aldığında **önce buradan ilgili dosyaya yönel**, gereksiz tarama yapma.

| Dosya | İçerik | Ne zaman |
|-------|--------|----------|
| [01-proje-genel-bakis.md](./01-proje-genel-bakis.md) | Amaç, klasörler, veri konumu, bilinen sınırlar | İlk başvuru |
| [02-veritabani.md](./02-veritabani.md) | Tablolar, görünümler, işlevler, sütun ekleme | Tablo/sorgu yazmadan önce |
| [03-arayuz.md](./03-arayuz.md) | Ortak bileşenler, yeni sekme, Excel/PDF, tuzaklar | Ekran tasarlarken |
| [04-is-akislari.md](./04-is-akislari.md) | Hakediş, tarihli ücret, bakiye, yedek | İş mantığı sorularında |
| [05-versiyonlama-ve-dagitim.md](./05-versiyonlama-ve-dagitim.md) | Sürüm aracı, paketler, Güncelle düğmesi, Defender | Görev bitince / yayında |
| [06-kodlama-standartlari.md](./06-kodlama-standartlari.md) | İsimlendirme, test | Kod yazmadan önce |

## Hızlı Kurallar

1. Çalışma zamanı bağımlılığı yalnızca **PyQt6**. Yeni paket ekleme.
2. `veri/` klasörüne dokunma; depo herkese açık.
3. Bakiye saklanmaz, `vCari`'den hesaplanır. Artı bakiye = personele ödenecek.
4. Kullanıcılarda dolu veritabanı var; sütun eklemek `ALTER TABLE` ister.
5. Kullanıcı metni HTML'e `htmlKacis()` ile girer.
6. Görev bitince: test → `versiyon.py kaydet`. `gonder` yalnızca kullanıcı isteyince.
7. `KuryeHakedis.exe` tek başına çalışır ve imzasızdır; ZIP'lerin içine koyma, gereksiz yere yeniden derleme.
8. Kalıcı dosya yolu için hep `db.KOK` kullan; exe'de `__file__` kapanışta silinen geçici klasördür.
