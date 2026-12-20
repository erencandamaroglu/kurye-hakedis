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

İlk kez indirenler `KuryeHakedis.exe`'yi veya GitHub'ın **Download ZIP** paketini (yaklaşık 300 KB, hep son sürüm) alır ve `kurulum.bat` çalıştırır. `KuryeHakedis.zip` (1.1.0) depoda duruyor ama README'den çıkarıldı: içeriği değişmediği hâlde 20.12.2026'da Defender engellemeye başladı.

## Güncelle düğmesi (`araclar/guncelleme.py`)

`surum.json` → sürüm büyükse sor → `app.zip` indir → SHA-256, içerik ve sözdizimi denetimi → veriyi yedekle → `app/` klasörünü değiştir → yeniden aç. Hata olursa eski `app/` geri konur.

- Yalnızca `app/` yenilenir. Python paketleri değişirse `surum.py` → `PAKET` artırılır; kullanıcı ZIP'i veya exe'yi yeniden indirmeye yönlendirilir. O zaman exe de yeniden üretilir.
- `.git` olan klasörde (geliştirici) düğme kurmaz, `git pull` der.
- `guncelleme/surum.json` alan adlarını değiştirme: eski sürümler `surum`, `paket`, `yenilikler`, `sha256` alanlarını okuyor.
- GitHub dosyaları birkaç dakika önbellekte tutabilir.

## GitHub "Download ZIP"

`versiyon/v*`, `KuryeHakedis.zip` ve `KuryeHakedis.exe` `.gitattributes` → `export-ignore` ile dışarıda kalır. İkisinden biri pakete girerse Defender paketin tamamını engelleyebilir. `versiyon/v*` girerse eski `guncelle.bat` dosyaları sürüm kayıtlarındaki `app/` klasörünü program sanar.

## Exe (`exe/`)

```bash
pip install PyQt6 pyinstaller==6.22.3     # gömülü python/ klasörüne değil, ayrı bir ortama
python exe/olustur.py                     # derler, --sinama ile dener, geçerse KuryeHakedis.exe'yi yeniler
```
Python, PyQt6 ve program tek dosyadadır (27 MB). Kullanıcının isteğiyle 20.12.2026'da 21 KB'lık açıcının yerine kondu; kalıp `muhasebe` projesinden alındı.

- **Açılış (`exe/baslat.py`):** `KOK`'u seçer, `KURYE_KOK` ortam değişkeniyle `veritabani.py`'ye bildirir. `KOK/app` içindeki sürüm exe'dekinden yeniyse onu, değilse exe'nin içindekini çalıştırır.
- **Güncelleme:** Exe'nin kendisi değişmez; Güncelle düğmesi aynı `app.zip`'i `KOK/app`'e koyar. Bu yüzden her sürümde exe üretme.
- **Ne zaman yeniden üretilir:** `QT_MODULLERI` dışında modül gerekince veya Python/PyQt6 sürümü değişince (`PAKET`'i artır) ya da `exe/baslat.py` değişince. `testler/test_exe.py` programın exe'de olmayan modül kullanmasını engeller.
- Önce `kaydet`, sonra `olustur.py`: exe'ye `app/surum.json`'daki sürüm gömülür.
- GitHub ZIP'inin dışında tutulur (`export-ignore`); ZIP'e girerse Defender paketin tamamını engelleyebilir.

## Windows Defender (önemli)

Exe imzasızdır; README engellenme ihtimalini söyler ve ZIP yolunu yedek olarak verir. Aralık 2026'da denenenler:

| Deneme | Sonuç |
|---|---|
| PyInstaller tek dosya, 1.0 | `Ulthar.A!ml` |
| PyInstaller klasör, ZIP içinde | `Ulthar.A!ml` |
| 21 KB'lık açıcı exe | 19.12'de `Wacatac.H!ml`, yeniden derlenmişi 20.12'de temiz |
| python.org'un imzalı Python'u + `baslat.bat`, ZIP içinde (1.1.0) | 19.12'de temiz, 20.12'de `Ulthar.A!ml` |
| Aynı paketin yeni kodla yeniden üretilmiş ZIP'i | `Wacatac.H!ml`; açılmış klasörü temiz |
| Yalnızca program dosyaları (`app.zip`) | temiz |
| Download ZIP paketi, büyük zip ve exe olmadan | temiz |
| PyInstaller tek dosya, 1.3.0 | 20.12'de yerel tarama ve indirme denetimi temiz |

Bulut kararı günden güne değişebiliyor; bir kez temiz çıkması garanti değildir.

`MpCmdRun` taraması yetmez; tarayıcı indirmesi ayrıca bulut denetiminden geçer. Yeni paket biçimini yayından önce tarayıcıyla indirip dene. Exe için gereken: kod imzalama sertifikası veya Microsoft'a yanlış alarm bildirimi.
