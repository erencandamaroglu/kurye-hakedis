# 05 - Versiyonlama ve Dağıtım

## Sürüm aracı (`versiyon/versiyon.py`)

Tam doküman: `versiyon/OKU-NASIL-CALISIR.md`. Saf Python.

`kaydet`, `geri` ve `geri-tek` aynı anda `app/surum.json`'u yeniler; program sürümünü oradan okur. Bu dosyayı elle değiştirme.

## Yayınlama

```bash
python versiyon/versiyon.py kaydet "Başlık" "Özet" <dosyalar> --detay "Kullanıcıya açıklama"
python versiyon/versiyon.py gonder --kuru
python versiyon/versiyon.py gonder
```
`gonder`: `paketle.py` → `git add` → kişisel veri denetimi → commit → etiket → push.

| Dosya | Kim kullanır | Ne zaman yenilenir |
|---|---|---|
| `guncelleme/surum.json` + `app.zip` | Programdaki Güncelle düğmesi | Her `gonder`'de |
| `KuryeHakedis.zip` | Artık önerilmiyor | Yalnızca `python paketle.py --tam` ile |

İlk kez indirenler GitHub'ın **Download ZIP** paketini (yaklaşık 300 KB, hep son sürüm) alır ve `kurulum.bat` çalıştırır. `KuryeHakedis.zip` (1.1.0) depoda duruyor ama README'den çıkarıldı: içeriği değişmediği hâlde 20.12.2026'da Defender engellemeye başladı.

## Güncelle düğmesi (`araclar/guncelleme.py`)

`surum.json` → sürüm büyükse sor → `app.zip` indir → SHA-256, içerik ve sözdizimi denetimi → veriyi yedekle → `app/` klasörünü değiştir → yeniden aç. Hata olursa eski `app/` geri konur.

- Yalnızca `app/` yenilenir. `python/` içindeki paketler değişirse `surum.py` → `PAKET` artırılır; kullanıcı ZIP'in tamamını indirmeye yönlendirilir. O zaman `KuryeHakedis.zip` içindeki `python/` elle yenilenir ve `paketle.py --tam` çalıştırılır.
- `.git` olan klasörde (geliştirici) düğme kurmaz, `git pull` der.
- `guncelleme/surum.json` alan adlarını değiştirme: eski sürümler `surum`, `paket`, `yenilikler`, `sha256` alanlarını okuyor.
- GitHub dosyaları birkaç dakika önbellekte tutabilir.

## GitHub "Download ZIP"

`versiyon/v*`, `KuryeHakedis.zip` ve `KuryeHakedis.exe` `.gitattributes` → `export-ignore` ile dışarıda kalır. İkisinden biri pakete girerse Defender paketin tamamını engelleyebilir. `versiyon/v*` girerse eski `guncelle.bat` dosyaları sürüm kayıtlarındaki `app/` klasörünü program sanar.

## Exe (`exe/`)

```bash
python exe/olustur.py        # KuryeHakedis.exe
```
`baslatici.cs` yalnızca `python/pythonw.exe` ile `app/main.py`'yi açar; tek başına çalışmaz. Windows'la gelen `csc.exe` derler. Program güncellenince yeniden üretmek gerekmez.

Kullanıcının isteğiyle 20.12.2026'da depoya ayrı dosya olarak kondu. İmzasız olduğu için Defender indirmeyi engelleyebilir; README bunu söyler ve `baslat.bat`'ı önerir. `.gitattributes` → `export-ignore` ile GitHub ZIP'inin dışında tutulur; `KuryeHakedis.zip` içine de konmaz, yoksa onlar da engellenebilir. Microsoft onayı yalnızca gönderilen dosya için geçerlidir; yeniden derlenen exe farklı dosyadır.

## Windows Defender (önemli)

İmzasız exe'yi ana indirme yapma. Aralık 2026'da denenenler:

| Deneme | Sonuç |
|---|---|
| PyInstaller tek dosya | `Ulthar.A!ml` |
| PyInstaller klasör, ZIP içinde | `Ulthar.A!ml` |
| 21 KB'lık açıcı exe | `Wacatac.H!ml` |
| python.org'un imzalı Python'u + `baslat.bat`, ZIP içinde (1.1.0) | 19.12'de temiz, 20.12'de `Ulthar.A!ml` |
| Aynı paketin yeni kodla yeniden üretilmiş ZIP'i | `Wacatac.H!ml`; açılmış klasörü temiz |
| Yalnızca program dosyaları (`app.zip`) | temiz |
| Download ZIP paketi, büyük zip ve exe olmadan | temiz |
| `KuryeHakedis.exe` (GitHub'dan) | 20.12'de temiz |

Bulut kararı günden güne değişebiliyor; bir kez temiz çıkması garanti değildir.

`MpCmdRun` taraması yetmez; tarayıcı indirmesi ayrıca bulut denetiminden geçer. Yeni paket biçimini yayından önce tarayıcıyla indirip dene. Exe için gereken: kod imzalama sertifikası veya Microsoft'a yanlış alarm bildirimi.
