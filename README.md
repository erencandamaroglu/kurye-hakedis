# Kurye Hakediş

**[Türkçe](#türkçe) · [English](#english)**

![Günlük giriş ekranı / Daily entry screen](docs/gunluk-giris.png)

---

## Türkçe

Kuryelerin saatlik ve kilometre başı ücretlerini, günlük çalışmasını ve yapılan ödemeleri tutan; her personel için ayrı cari (bakiye) hesabı çıkaran Windows masaüstü programı. Veriler kendi bilgisayarınızda kalır, kullanırken internet gerekmez.

**[⬇ KuryeHakedis.zip dosyasını indir](https://github.com/erencandamaroglu/kurye-hakedis/raw/main/KuryeHakedis.zip)** (kurulum gerekmez)

### Özellikler

- **Günlük giriş:** Tüm personelin saat, km, ek ve ödenen tutarı tek tabloda girilir. Hakediş ve gün sonu bakiye otomatik hesaplanır.
- **Tarihli ücretler:** Zam yapıldığında yeni ücret geçerlilik tarihiyle eklenir, eski günler eski ücretle kalır.
- **Cari hesap:** Ödeme, avans, prim, kesinti ve devir hareketleri ile yürüyen bakiye.
- **Çıktı:** Cari ekstresi yazdırılır, PDF veya Excel olarak kaydedilir. Özet ve kayıt listeleri Excel'e aktarılır.
- **Otomatik yedek:** Her gün ilk açılışta yedek alınır, son 90 otomatik yedek saklanır. Yedekten geri yükleme programın içindedir.
- **Program içinden güncelleme:** **Güncelle** düğmesi GitHub'da yeni sürüm olup olmadığına bakar ve onayınızla kurar.
- **Taşınabilir:** Program ve veriler aynı klasörde durur. Klasörü başka bilgisayara kopyalamak yeterlidir.

| Özet | Cari |
|---|---|
| ![Özet ekranı](docs/ozet.png) | ![Cari ekranı](docs/cari.png) |

Ekran görüntülerindeki kişiler ve tutarlar örnektir.

### Kurulum

64 bit Windows 10 veya 11 gerekir. İki yoldan birini seçin; ikisinde de Python kurmanız gerekmez.

#### Hazır program (önerilen)

1. [KuryeHakedis.zip](https://github.com/erencandamaroglu/kurye-hakedis/raw/main/KuryeHakedis.zip) dosyasını indirin, sağ tıklayıp **Tümünü ayıkla** ile bir klasöre çıkarın (ör. `Belgeler`). `Program Files` gibi korumalı bir klasör seçmeyin.
2. Çıkan `KuryeHakedis` klasöründeki `baslat.bat` dosyasına çift tıklayın.
3. Sağ üstteki **Güncelle** düğmesine basıp son sürüme geçin; ZIP'in içindeki program her sürümde yenilenmez.
4. Kayıtlar aynı klasörde oluşan `veri` klasöründe tutulur. Programı taşırken `KuryeHakedis` klasörünün tamamını taşıyın.

**Exe ile açmak isterseniz:** [KuryeHakedis.exe](https://github.com/erencandamaroglu/kurye-hakedis/raw/main/KuryeHakedis.exe) dosyasını indirip aynı klasöre, `baslat.bat` dosyasının yanına koyun. Exe yalnızca programı açar, tek başına çalışmaz. İmzasız olduğu için Windows Defender indirmeyi engelleyebilir; o durumda `baslat.bat` kullanın, aynı işi yapar.

Dosya internetten indirildiği için Windows ilk açılışta SmartScreen uyarısı gösterebilir. Devam etmek için **Ek bilgi → Yine de çalıştır** seçin.

#### Kaynak dosyalarla

Yaklaşık 300 MB boş alan ve kurulum sırasında internet gerekir.

1. Bu sayfada **Code → Download ZIP** ile dosyaları indirin ve bir klasöre çıkarın. `Program Files` gibi korumalı bir klasör seçmeyin.
2. `kurulum.bat` dosyasını bir kez çalıştırın. Python'u ve gerekli paketleri program klasörünün içine indirir.
3. Programı `baslat.bat` ile açın.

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

Tüm kayıtlar program klasöründeki `veri/personel.db` dosyasında (SQLite), yedekler `veri/yedek/` klasöründe durur. `veri/` klasörü `.gitignore` içindedir. Personel bilgisi içerdiği için bu klasörü herkese açık bir yerde paylaşmayın.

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
| `exe/` | `KuryeHakedis.exe` kaynak kodu ve derleme betiği |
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

**[⬇ Download KuryeHakedis.zip](https://github.com/erencandamaroglu/kurye-hakedis/raw/main/KuryeHakedis.zip)** (no installation)

The interface is in Turkish and amounts are in Turkish lira (₺). Turkish labels are given below next to their English meaning.

### Features

- **Daily entry:** Enter hours, kilometres, extras and payments for the whole team in one table. Earnings and the end-of-day balance are calculated automatically.
- **Dated rates:** A raise is added with its effective date, so earlier days keep the old rate.
- **Accounts:** Payments, advances, bonuses, deductions and opening balances, with a running balance.
- **Output:** Print account statements or save them as PDF or Excel. Summaries and record lists export to Excel.
- **Automatic backups:** A backup is made the first time the app opens each day, and the last 90 automatic backups are kept. You can restore one from inside the app.
- **In-app updates:** The **Güncelle** (Update) button checks GitHub for a new version and installs it once you confirm.
- **Portable:** The app and its data live in the same folder. Copy the folder to move to another computer.

The people and amounts in the screenshots are sample data.

### Installation

You need 64-bit Windows 10 or 11. Choose one of the two options below; neither requires installing Python.

#### Ready-to-run app (recommended)

1. Download [KuryeHakedis.zip](https://github.com/erencandamaroglu/kurye-hakedis/raw/main/KuryeHakedis.zip), right-click it and choose **Extract All** to a folder such as `Documents`. Avoid protected folders such as `Program Files`.
2. In the extracted `KuryeHakedis` folder, double-click `baslat.bat` (start).
3. Click **Güncelle** (Update) at the top right to get the latest version. The app inside the ZIP is not refreshed for every release.
4. Records are kept in a `veri` folder created in the same place. To move the app, move the whole `KuryeHakedis` folder.

**If you prefer an exe:** Download [KuryeHakedis.exe](https://github.com/erencandamaroglu/kurye-hakedis/raw/main/KuryeHakedis.exe) and put it in the same folder, next to `baslat.bat`. The exe only opens the app and does not work on its own. It is not signed, so Windows Defender may block the download; in that case use `baslat.bat`, which does the same thing.

Because the file was downloaded from the internet, Windows SmartScreen may show a warning the first time. To continue, choose **More info → Run anyway**.

#### From the source files

You need about 300 MB of free space and an internet connection during setup.

1. On this page, choose **Code → Download ZIP** and extract the files. Avoid protected folders such as `Program Files`.
2. Run `kurulum.bat` (setup) once. It downloads Python and the required packages into the app folder.
3. Open the app with `baslat.bat` (start).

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

All records are stored in `veri/personel.db` (SQLite) inside the app folder, with backups in `veri/yedek/`. The `veri/` folder is listed in `.gitignore`. It contains staff details, so do not share it publicly.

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
| `exe/` | Source and build script for `KuryeHakedis.exe` |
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
