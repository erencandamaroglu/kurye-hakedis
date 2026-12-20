# Kurye Hakediş

**[Türkçe](#türkçe) · [English](#english)**

![Günlük giriş ekranı / Daily entry screen](docs/gunluk-giris.png)

---

## Türkçe

Kuryelerin saatlik ve kilometre başı ücretlerini, günlük çalışmasını ve yapılan ödemeleri tutan; her personel için ayrı cari (bakiye) hesabı çıkaran Windows masaüstü programı. Veriler kendi bilgisayarınızda kalır, kullanırken internet gerekmez.

**[⬇ Programı indir (exe, 27 MB)](https://github.com/erencandamaroglu/kurye-hakedis/raw/main/KuryeHakedis.exe)** · [diğer yol: ZIP](#zip-ile-kurulum)

### Özellikler

- **Günlük giriş:** Tüm personelin saat, km, ek ve ödenen tutarı tek tabloda girilir. Hakediş ve gün sonu bakiye otomatik hesaplanır.
- **Tarihli ücretler:** Zam yapıldığında yeni ücret geçerlilik tarihiyle eklenir, eski günler eski ücretle kalır.
- **Cari hesap:** Ödeme, avans, prim, kesinti ve devir hareketleri ile yürüyen bakiye.
- **Çıktı:** Cari ekstresi yazdırılır, PDF veya Excel olarak kaydedilir. Özet ve kayıt listeleri Excel'e aktarılır.
- **Otomatik yedek:** Her gün ilk açılışta yedek alınır, son 90 otomatik yedek saklanır. Yedekten geri yükleme programın içindedir.
- **Program içinden güncelleme:** **Güncelle** düğmesi GitHub'da yeni sürüm olup olmadığına bakar ve onayınızla kurar.
- **Kurulumsuz:** Tek bir exe dosyasıdır, indirip açmanız yeterlidir.

| Özet | Cari |
|---|---|
| ![Özet ekranı](docs/ozet.png) | ![Cari ekranı](docs/cari.png) |

Ekran görüntülerindeki kişiler ve tutarlar örnektir.

### Kurulum

64 bit Windows 10 veya 11 gerekir.

1. [KuryeHakedis.exe](https://github.com/erencandamaroglu/kurye-hakedis/raw/main/KuryeHakedis.exe) dosyasını indirin ve istediğiniz yere koyun (ör. Masaüstü).
2. Çift tıklayıp açın. Yanında başka dosya gerekmez, internet gerekmez.

Exe imzasız olduğu için Windows ilk açılışta SmartScreen uyarısı gösterebilir. Devam etmek için **Ek bilgi → Yine de çalıştır** seçin. Windows Defender indirmeyi engellerse aşağıdaki ZIP yolunu kullanın.

#### ZIP ile kurulum

Aynı programdır. Program ve kayıtlar tek klasörde durur, klasörü kopyalayarak başka bilgisayara taşıyabilirsiniz. Yaklaşık 300 MB boş alan ve kurulum sırasında internet gerekir. Python kurmanız gerekmez.

1. [ZIP dosyasını](https://github.com/erencandamaroglu/kurye-hakedis/archive/refs/heads/main.zip) indirin, sağ tıklayıp **Tümünü ayıkla** ile bir klasöre çıkarın (ör. `Belgeler`). `Program Files` gibi korumalı bir klasör seçmeyin.
2. Çıkan klasördeki `kurulum.bat` dosyasını bir kez çalıştırın. Python'u ve PyQt6'yı resmî kaynaklarından bu klasörün içine indirir, bilgisayara başka bir şey kurmaz.
3. Programı `baslat.bat` ile açın.

Kayıtlar aynı klasörde oluşan `veri` klasöründe tutulur. Programı taşırken klasörün tamamını taşıyın; yeni bilgisayarda kurulum gerekmez.

ZIP ile kurduktan sonra exe'ye geçmek isterseniz exe'yi `baslat.bat` dosyasının yanına koyun; aynı kayıtları kullanır.

Masaüstü kısayolu için: **Ayarlar → Masaüstüne kısayol oluştur**.

### Kullanım

1. **Personel → + Yeni personel:** Ad, saatlik ücret ve varsa km ücretini girin.
2. **Günlük Giriş:** Tarihi seçin, saat, km ve o gün ödenen tutarı yazın, **Kaydet**'e basın (Ctrl+S).
3. **Cari:** Toplu ödeme, avans, prim ve kesintileri buradan girin.
4. **Ücret değişikliği:** Personel sekmesinde **+ Yeni ücret** ile geçerlilik tarihini girin.
5. **Eski bakiye:** Programa geçerken kalan bakiyeyi **Cari → + Avans / Prim / Kesinti → Devir** ile girin.

> Hakediş = saat × saatlik ücret + km × km ücreti + ek
>
> Bakiye artı ise personele ödenecek tutardır, eksi ise fazla ödeme veya avanstır.

### Güncelleme

Programın sağ üstündeki **Güncelle** düğmesine basın. Yeni sürüm varsa onayınızla verileri yedekler, program dosyalarını yeniler ve programı yeniden açar. Kayıtlarınız korunur. Program GitHub'a yalnızca bu düğmeye basınca bağlanır ve kayıtlarınızı göndermez.

Düğmenin olmadığı eski bir sürümdeyseniz programı kapatın, yeni ZIP'i aynı yere çıkarın ve dosyaların üzerine yazılmasını onaylayın.

**Kaynak dosyalarla kurduysanız** Python paketlerini de yenilemek için:

1. Programı kapatın.
2. Bu sayfadan ZIP'i yeniden indirin, adını `guncelleme.zip` yapıp program klasörüne koyun.
3. `guncelle.bat` dosyasını çalıştırın. Önce verileri yedekler, sonra program dosyalarını ve paketleri yeniler. Kayıtlarınıza dokunmaz.

### Veriler ve gizlilik

Tüm kayıtlar `personel.db` dosyasında (SQLite), yedekler yanındaki `yedek` klasöründe durur:

| Nasıl açıyorsunuz? | Kayıtların yeri |
|---|---|
| Tek başına exe | `%APPDATA%\KuryeHakedis\veri` |
| ZIP ile kurulum (`baslat.bat` veya yanındaki exe) | Program klasöründeki `veri` |

Kullandığınız yol **Ayarlar** sekmesinde yazar. Tek başına exe'de kayıtlar exe'nin içinde değildir: exe'yi taşımak veya silmek kayıtları etkilemez. Başka bilgisayara geçerken **Ayarlar → Şimdi yedekle** ile aldığınız dosyayı yeni bilgisayarda **Yedekten geri yükle** ile açın.

Kayıtlar personel bilgisi içerir, herkese açık bir yerde paylaşmayın.

### Geliştiriciler için

Python 3.10 veya üstü gerekir. Arayüz için PyQt6 kullanılır, geri kalan her şey Python'un standart kütüphanesiyle yazılmıştır. Windows'ta kaynak koddan çalıştırmak için:

```bat
git clone https://github.com/erencandamaroglu/kurye-hakedis.git
cd kurye-hakedis
pip install -r requirements.txt
python app\main.py
```

| Yol | İçerik |
|---|---|
| `app/main.py` | Giriş noktası |
| `app/veritabani.py` | Veritabanı şeması, bakiye hesabı, yedekleme |
| `app/sayfalar/` | Sekmeler |
| `app/diyaloglar/` | Kayıt ekleme ve düzenleme pencereleri |
| `app/araclar/` | Tablo, biçimlendirme, Excel ve PDF yardımcıları |
| `exe/` | `KuryeHakedis.exe` başlatıcısı ve derleme betiği (`pip install pyinstaller`, `python exe/olustur.py`) |
| `testler/` | Testler |
| `versiyon/` | Sürüm aracı ve sürüm kayıtları ([nasıl çalışır](versiyon/OKU-NASIL-CALISIR.md)) |
| `hafiza/` | Geliştirici notları |
| `paketle.py` | **Güncelle** düğmesinin indirdiği `guncelleme/` dosyalarını yeniler |

Testleri çalıştırmak, değişikliği yeni sürüm olarak kaydetmek ve yayınlamak için:

```bat
python -m unittest discover -s testler -t .
python versiyon\versiyon.py kaydet "Başlık" "Ne yapıldı" app\sayfalar\cari.py --detay "Kullanıcıya açıklama"
python versiyon\versiyon.py gonder
```

---

## English

Kurye Hakediş ("courier earnings") is a Windows desktop app that tracks couriers' hourly and per-kilometre rates, daily work and payments, and keeps a running balance for each person. Your data stays on your own computer, and you can use the app offline.

**[⬇ Download the app (exe, 27 MB)](https://github.com/erencandamaroglu/kurye-hakedis/raw/main/KuryeHakedis.exe)** · [alternative: ZIP](#installing-from-the-zip)

The interface is in Turkish and amounts are in Turkish lira (₺). Turkish labels are given below next to their English meaning.

### Features

- **Daily entry:** Enter hours, kilometres, extras and payments for the whole team in one table. Earnings and the end-of-day balance are calculated automatically.
- **Dated rates:** A raise is added with its effective date, so earlier days keep the old rate.
- **Accounts:** Payments, advances, bonuses, deductions and opening balances, with a running balance.
- **Output:** Print account statements or save them as PDF or Excel. Summaries and record lists export to Excel.
- **Automatic backups:** A backup is made the first time the app opens each day, and the last 90 automatic backups are kept. You can restore one from inside the app.
- **In-app updates:** The **Güncelle** (Update) button checks GitHub for a new version and installs it once you confirm.
- **No installation:** It is a single exe file. Download it and open it.

The people and amounts in the screenshots are sample data.

### Installation

You need 64-bit Windows 10 or 11.

1. Download [KuryeHakedis.exe](https://github.com/erencandamaroglu/kurye-hakedis/raw/main/KuryeHakedis.exe) and put it anywhere you like, such as the desktop.
2. Double-click to open it. It needs no other files and no internet connection.

The exe is not signed, so Windows SmartScreen may show a warning the first time. To continue, choose **More info → Run anyway**. If Windows Defender blocks the download, use the ZIP below.

#### Installing from the ZIP

This is the same app. The app and its records stay in one folder, so you can move to another computer by copying it. You need about 300 MB of free space and an internet connection during setup. You do not need to install Python.

1. Download the [ZIP file](https://github.com/erencandamaroglu/kurye-hakedis/archive/refs/heads/main.zip), right-click it and choose **Extract All** to a folder such as `Documents`. Avoid protected folders such as `Program Files`.
2. Run `kurulum.bat` (setup) once in the extracted folder. It downloads Python and PyQt6 from their official sources into this folder and installs nothing else on the computer.
3. Open the app with `baslat.bat` (start).

Records are kept in a `veri` folder created in the same place. To move the app, move the whole folder; the new computer needs no setup.

To switch to the exe after installing from the ZIP, put the exe next to `baslat.bat`. It uses the same records.

To add a desktop shortcut, go to **Ayarlar** (Settings) **→ Masaüstüne kısayol oluştur**.

### Usage

1. **Personel** (Staff) **→ + Yeni personel:** Enter the name, hourly rate and, if any, the per-km rate.
2. **Günlük Giriş** (Daily entry): Pick the date, enter hours, kilometres and the amount paid that day, then press **Kaydet** (Save, Ctrl+S).
3. **Cari** (Accounts): Record lump-sum payments, advances, bonuses and deductions.
4. **Rate changes:** On the Personel tab, use **+ Yeni ücret** and set the effective date.
5. **Existing balances:** When you start using the app, enter them under **Cari → + Avans / Prim / Kesinti → Devir** (opening balance).

> Earnings = hours × hourly rate + km × per-km rate + extras
>
> A positive balance is owed to the courier. A negative balance is an overpayment or advance.

### Updating

Click **Güncelle** (Update) at the top right of the app. If there is a new version, it asks you first, then backs up your data, replaces the app files and reopens the app. Your records are kept. The app only contacts GitHub when you click this button, and it does not send your records.

If your version is too old to have the button, close the app, extract the new ZIP to the same place and confirm overwriting the files.

**If you set it up from the source files** and also want to update the Python packages:

1. Close the app.
2. Download the ZIP from this page again, rename it to `guncelleme.zip` and put it in the app folder.
3. Run `guncelle.bat` (update). It backs up your data first, then refreshes the app files and packages. Your records are not changed.

### Data and privacy

All records are stored in `personel.db` (SQLite), with backups in the `yedek` folder next to it:

| How you open the app | Where the records are |
|---|---|
| The exe on its own | `%APPDATA%\KuryeHakedis\veri` |
| ZIP installation (`baslat.bat`, or the exe next to it) | `veri` in the app folder |

The **Ayarlar** (Settings) tab shows the path in use. With the exe on its own, the records are not inside the exe, so moving or deleting the exe does not affect them. To move to another computer, make a backup with **Ayarlar → Şimdi yedekle** (Back up now) and open that file on the new computer with **Yedekten geri yükle** (Restore from backup).

The records contain staff details, so do not share them publicly.

### For developers

Requires Python 3.10+. The interface uses PyQt6; everything else is written with the Python standard library. To run from source on Windows:

```bat
git clone https://github.com/erencandamaroglu/kurye-hakedis.git
cd kurye-hakedis
pip install -r requirements.txt
python app\main.py
```

| Path | Contents |
|---|---|
| `app/main.py` | Entry point |
| `app/veritabani.py` | Database schema, balance calculation, backups |
| `app/sayfalar/` | Tabs |
| `app/diyaloglar/` | Dialogs for adding and editing records |
| `app/araclar/` | Table, formatting, Excel and PDF helpers |
| `exe/` | Launcher and build script for `KuryeHakedis.exe` (`pip install pyinstaller`, `python exe/olustur.py`) |
| `testler/` | Tests |
| `versiyon/` | Version tool and version records ([guide, in Turkish](versiyon/OKU-NASIL-CALISIR.md)) |
| `hafiza/` | Developer notes, in Turkish |
| `paketle.py` | Refreshes the `guncelleme/` files that the update button downloads |

To run the tests, record a change as a new version and publish it:

```bat
python -m unittest discover -s testler -t .
python versiyon\versiyon.py kaydet "Title" "What changed" app\sayfalar\cari.py --detay "Note for users"
python versiyon\versiyon.py gonder
```
