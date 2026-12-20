# Versiyonlama Sistemi — Nasıl Çalışır

Her görev geri alınabilir bir **versiyon**dur. Git'ten bağımsız çalışır; GitHub'a gönderim ayrı bir adımdır. Araç yalnızca Python'un standart kütüphanesini kullanır.

Komutlar proje klasöründe çalıştırılır. Bilgisayarda Python kurulu değilse `python` yerine `python\python.exe` yazın.

## Klasör yapısı

```
versiyon/
├── versiyon.py               komut satırı aracı
├── index.json                sürüm listesi
├── v1.2.0.0-slug/
│   ├── manifest.json         dosya listesi ve işlem tipleri
│   ├── onceki/<yol>          değişiklik öncesi (geri almak için)
│   └── sonraki/<yol>         değişiklik sonrası
├── .ayna/<yol>               dosyaların son kayıtlı hâli (GitHub'a gitmez, klonda yeniden kurulur)
└── .geri-yedek/<zaman>/      geri almadan önceki güvenlik yedeği (GitHub'a gitmez)
app/surum.json                programın okuduğu sürüm bilgisi; araç üretir, elle değiştirilmez
```

## Sürüm numarası

`vANA.MODULEKLE.MODULGUNCELLE.ARAYUZ`. Üst hane artınca alt haneler sıfırlanır.

| Hane | Ne zaman | Bayrak |
|---|---|---|
| 1 | Ana sürüm | `--ana` |
| 2 | Yeni modül | `--modul-ekle` |
| 3 | Modül güncelleme | `--modul-guncelle` |
| 4 | Ufak arayüz işi, düzeltme | (varsayılan) |

## Komutlar

| Komut | İş |
|---|---|
| `python versiyon/versiyon.py kaydet "Başlık" "Açıklama" <dosya...> [bayraklar]` | Yeni sürüm |
| `python versiyon/versiyon.py yedekle <dosya...>` | Hiç versiyonlanmamış dosyayı **düzenlemeden önce** yakala |
| `python versiyon/versiyon.py liste` | Sürüm listesi |
| `python versiyon/versiyon.py goster <id>` | Sürüm ayrıntısı |
| `python versiyon/versiyon.py geri <id>` | O sürümün sonundaki duruma dön |
| `python versiyon/versiyon.py geri-tek <id>` | Yalnızca o sürümü geri al |
| `python versiyon/versiyon.py gonder [--kuru]` | Paketle + commit + etiket + GitHub'a push |

`--herkes` sürümü programdaki **Ayarlar → Sürüm geçmişi** penceresinde gösterir. `--detay "..."` aynı işi yapar ve kullanıcıya gösterilecek açıklamayı ekler.

## Kurallar

- İşlem tipi otomatiktir: aynada yok + diskte var = `insert`; ikisi de var = `update`; yalnızca aynada var = `delete`. Sildiğin dosyayı da `kaydet`'e yaz.
- 2 MB üstü ve ikili dosyaların içeriği saklanmaz; `geri` bunları geri getiremez (git geçmişinden alınır).
- Geri alınan sürümün numarası yeniden kullanılmaz. İlk sürüm geri alınamaz.
- `veri/` klasörü, veritabanları ve hata kaydı hiçbir zaman saklanmaz ve gönderilmez.
- `geri` kullanıcılara ulaşmaz: programlar eski numaraya güncellenmez. Geri dönülen hâli yayınlamak için bir `kaydet` daha yapıp `gonder` çalıştır.
