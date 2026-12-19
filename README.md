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
- **Taşınabilir:** Program ve veriler aynı klasörde durur. Klasörü başka bilgisayara kopyalamak yeterlidir.

| Özet | Cari |
|---|---|
| ![Özet ekranı](docs/ozet.png) | ![Cari ekranı](docs/cari.png) |

Ekran görüntülerindeki kişiler ve tutarlar örnektir.

### Kurulum

64 bit Windows 10 veya 11 gerekir. İki yoldan birini seçin; ikisinde de Python kurmanız gerekmez.

#### Hazır program (önerilen)

1. [KuryeHakedis.zip](https://github.com/erencandamaroglu/kurye-hakedis/raw/main/KuryeHakedis.zip) dosyasını indirin, sağ tıklayıp **Tümünü ayıkla** ile bir klasöre çıkarın (ör. `Belgeler`). `Program Files` gibi korumalı bir klasör seçmeyin.
2. Çıkan `KuryeHakedis` klasöründeki `KuryeHakedis.exe` dosyasını açın. Exe, yanındaki `_internal` klasörü olmadan çalışmaz.
3. Kayıtlar aynı klasörde oluşan `veri` klasöründe tutulur. Programı taşırken `KuryeHakedis` klasörünün tamamını taşıyın.

Exe dijital imzalı olmadığı için Windows ilk açılışta SmartScreen uyarısı gösterebilir. Devam etmek için **Ek bilgi → Yine de çalıştır** seçin.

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

**Hazır programı kullanıyorsanız:** Programı kapatın, yeni ZIP'i aynı yere çıkarın ve dosyaların üzerine yazılmasını onaylayın. ZIP'te `veri` klasörü yoktur, kayıtlarınız korunur.

**Kaynak dosyaları kullanıyorsanız:**

1. Programı kapatın.
2. Bu sayfadan ZIP'i yeniden indirin, adını `guncelleme.zip` yapıp program klasörüne koyun.
3. `guncelle.bat` dosyasını çalıştırın. Önce verileri yedekler, sonra program dosyalarını ve paketleri yeniler. Kayıtlarınıza dokunmaz.

### Veriler ve gizlilik

Tüm kayıtlar program klasöründeki `veri/personel.db` dosyasında (SQLite), yedekler `veri/yedek/` klasöründe durur. `veri/` klasörü `.gitignore` içindedir. Personel bilgisi içerdiği için bu klasörü herkese açık bir yerde paylaşmayın.

### Geliştiriciler için

Python 3.10 veya üstü, PyQt6, openpyxl ve SQLite kullanılır. Windows'ta kaynak koddan çalıştırmak için:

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
| `KuryeHakedis.spec` | Exe derleme ayarları (PyInstaller) |

Exe'yi yeniden derlemek için (sonuç `dist\KuryeHakedis` klasöründe oluşur):

```bat
pip install pyinstaller
pyinstaller KuryeHakedis.spec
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
- **Portable:** The app and its data live in the same folder. Copy the folder to move to another computer.

The people and amounts in the screenshots are sample data.

### Installation

You need 64-bit Windows 10 or 11. Choose one of the two options below; neither requires installing Python.

#### Ready-to-run app (recommended)

1. Download [KuryeHakedis.zip](https://github.com/erencandamaroglu/kurye-hakedis/raw/main/KuryeHakedis.zip), right-click it and choose **Extract All** to a folder such as `Documents`. Avoid protected folders such as `Program Files`.
2. Open `KuryeHakedis.exe` in the extracted `KuryeHakedis` folder. The exe does not work without the `_internal` folder next to it.
3. Records are kept in a `veri` folder created in the same place. To move the app, move the whole `KuryeHakedis` folder.

The exe is not digitally signed, so Windows SmartScreen may show a warning the first time. To continue, choose **More info → Run anyway**.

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

**If you use the ready-to-run app:** Close it, extract the new ZIP to the same place and confirm overwriting the files. The ZIP has no `veri` folder, so your records are kept.

**If you use the source files:**

1. Close the app.
2. Download the ZIP from this page again, rename it to `guncelleme.zip` and put it in the app folder.
3. Run `guncelle.bat` (update). It backs up your data first, then refreshes the app files and packages. Your records are not changed.

### Data and privacy

All records are stored in `veri/personel.db` (SQLite) inside the app folder, with backups in `veri/yedek/`. The `veri/` folder is listed in `.gitignore`. It contains staff details, so do not share it publicly.

### For developers

Built with Python 3.10+, PyQt6, openpyxl and SQLite. To run from source on Windows:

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
| `KuryeHakedis.spec` | Exe build settings (PyInstaller) |

To rebuild the exe (the result is created in `dist\KuryeHakedis`):

```bat
pip install pyinstaller
pyinstaller KuryeHakedis.spec
```
