"""Ayarlar: firma adı, yedekleme / geri yükleme, masaüstü kısayolu, kullanım bilgisi."""
import subprocess
import sys
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFileDialog, QFormLayout, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QVBoxLayout

import surum
import veritabani as db
from araclar.aktarim import dosyaAc
from araclar.mesaj import bilgi, hata, sor
from diyaloglar.surum_gecmisi import SurumGecmisi
from sayfalar.temel import TemelSayfa

KULLANIM = """
<b>1. Personel ekleyin</b> — Personel sekmesi → "+ Yeni personel". Saatlik ücret ve (varsa) KM ücreti girilir.<br>
<b>2. Her gün</b> — Günlük Giriş sekmesinde tarihi seçin, her personelin saatini, km'sini ve o gün ödenen
tutarı yazın, <b>Kaydet</b>'e basın (Ctrl+S). Hakediş ve bakiye kendiliğinden hesaplanır.<br>
<b>3. Ödemeler</b> — Gün içinde ödenen tutar Günlük Giriş'teki "Ödenen" sütununa yazılır. Haftalık / aylık
toplu ödeme, avans, prim veya kesinti için Cari sekmesindeki butonları kullanın.<br>
<b>4. Ücret değişince</b> — Personel sekmesinde "+ Yeni ücret" ile hangi tarihten geçerli olduğunu girin;
eski günler eski ücretle kalır.<br>
<b>5. Programa geçerken</b> — Personelin önceden kalan bakiyesi varsa Cari → "Avans / Prim / Kesinti" → tür:
<i>Devir</i> ile açılış bakiyesi girin.<br><br>
<b>Güncelleme:</b> Sağ üstteki <b>Güncelle</b> düğmesi GitHub'da yeni sürüm olup olmadığına bakar.<br>
<b>Taşıma:</b> """ + (
    """Kayıtlar exe'nin içinde değildir. Başka bilgisayara geçerken <b>Şimdi yedekle</b>'ye basın, yedek klasöründeki en
yeni dosyayı exe ile birlikte götürün ve orada <b>Yedekten geri yükle</b> ile açın."""
    if db.EXE_MI else
    """Program klasörünü olduğu gibi (veri klasörü dahil) başka bilgisayara kopyalayıp <b>baslat.bat</b> ile
açabilirsiniz; kurulum gerekmez.""")


class AyarlarSayfasi(TemelSayfa):
    baslik = "Ayarlar"

    def __init__(self, anaPencere):
        super().__init__(anaPencere)
        self.ustSatir.addStretch()

        firmaKutusu = QGroupBox("Firma")
        firmaFormu = QFormLayout(firmaKutusu)
        self.firmaAdiKutusu = QLineEdit()
        self.firmaAdiKutusu.setPlaceholderText("Ekstre ve çıktılarda başlıkta görünür")
        self.firmaAdiKutusu.editingFinished.connect(self.firmaKaydet)
        firmaFormu.addRow("Firma adı", self.firmaAdiKutusu)
        self.duzen.addWidget(firmaKutusu)

        yedekKutusu = QGroupBox("Veri ve yedekleme")
        yedekDuzeni = QVBoxLayout(yedekKutusu)
        self.veriEtiketi = QLabel()
        self.veriEtiketi.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        yedekDuzeni.addWidget(self.veriEtiketi)
        butonlar = QHBoxLayout()
        butonlar.addWidget(self.buton("Şimdi yedekle", self.simdiYedekle, birincil=True))
        butonlar.addWidget(self.buton("Yedek klasörünü aç", lambda: dosyaAc(db.YEDEK_KLASORU)))
        butonlar.addWidget(self.buton("Yedekten geri yükle…", self.geriYukle))
        butonlar.addStretch()
        yedekDuzeni.addLayout(butonlar)
        self.duzen.addWidget(yedekKutusu)

        kisayolKutusu = QGroupBox("Kısayol")
        kisayolDuzeni = QHBoxLayout(kisayolKutusu)
        kisayolDuzeni.addWidget(QLabel("Programı masaüstünden açmak için kısayol oluşturur (her bilgisayarda bir kez)."))
        kisayolDuzeni.addStretch()
        kisayolDuzeni.addWidget(self.buton("Masaüstüne kısayol oluştur", self.kisayolOlustur))
        self.duzen.addWidget(kisayolKutusu)

        surumKutusu = QGroupBox("Sürüm")
        surumDuzeni = QHBoxLayout(surumKutusu)
        surumDuzeni.addWidget(QLabel(f"Yüklü sürüm: <b>{surum.SURUM}</b>"))
        surumDuzeni.addStretch()
        surumDuzeni.addWidget(self.buton("Sürüm geçmişi", lambda: SurumGecmisi(self).exec()))
        self.duzen.addWidget(surumKutusu)

        kullanimKutusu = QGroupBox("Nasıl kullanılır?")
        kullanimDuzeni = QVBoxLayout(kullanimKutusu)
        kullanimEtiketi = QLabel(KULLANIM)
        kullanimEtiketi.setWordWrap(True)
        kullanimDuzeni.addWidget(kullanimEtiketi)
        self.duzen.addWidget(kullanimKutusu)
        self.duzen.addStretch()
        self.yenile()  # yerleşim ilk çizimde dolu metne göre hesaplansın

    def yenile(self):
        self.firmaAdiKutusu.setText(db.ayarAl("firmaAdi", ""))
        boyut = db.DB_YOLU.stat().st_size / 1024 if db.DB_YOLU.exists() else 0
        yedekler = db.yedekler()
        sonYedek = yedekler[0].name if yedekler else "henüz yok"
        self.veriEtiketi.setText(
            f"Veri dosyası: <b>{db.DB_YOLU}</b> ({boyut:,.0f} KB)<br>"
            f"Program her gün ilk açılışta otomatik yedek alır; son {db.YEDEK_SAKLA} günlük yedek saklanır.<br>"
            f"Toplam {len(yedekler)} yedek · En son: {sonYedek}")
        self.veriEtiketi.setMinimumHeight(self.veriEtiketi.sizeHint().height())

    def firmaKaydet(self):
        db.ayarYaz("firmaAdi", self.firmaAdiKutusu.text().strip())
        self.anaPencere.basligiGuncelle()

    def simdiYedekle(self):
        yol = db.yedekle("elle")
        self.yenile()
        self.anaPencere.durumMesaji(f"Yedek alındı: {yol.name}")

    def geriYukle(self):
        yol, _ = QFileDialog.getOpenFileName(self, "Geri yüklenecek yedeği seçin", str(db.YEDEK_KLASORU),
                                             "Veritabanı yedeği (*.db)")
        if not yol:
            return
        if not sor(self, "Geri yükle", f"{Path(yol).name} geri yüklensin mi?\n\n"
                                       "Şu anki veriler bu yedekteki verilerle DEĞİŞTİRİLİR. "
                                       "(Değiştirmeden önce mevcut verinin de yedeği alınır.)",
                   evet="Geri yükle", tehlikeli=True):
            return
        try:
            db.geriYukle(yol)
        except Exception as hataNesnesi:  # noqa: BLE001
            hata(self, "Geri yüklenemedi", str(hataNesnesi))
            return
        self.yenile()
        self.anaPencere.basligiGuncelle()
        bilgi(self, "Geri yüklendi", "Yedek geri yüklendi.")

    def kisayolOlustur(self):
        if db.EXE_MI:
            hedef = ikon = Path(sys.executable)
            arguman = ""
        else:
            hedef = Path(sys.executable).with_name("pythonw.exe")
            arguman = f'"{db.KOK / "app" / "main.py"}"'
            ikon = db.KOK / "app" / "ikon.ico"
        # WScript.Shell, Türkçe olmayan Windows'ta "ş" içeren adla kaydedemez: önce düz adla kaydedilir
        komut = (
            "$ErrorActionPreference='Stop';"
            "$m=[Environment]::GetFolderPath('Desktop');"
            "$g=Join-Path $m 'KuryeHakedis.lnk';"
            "$k=(New-Object -ComObject WScript.Shell).CreateShortcut($g);"
            f"$k.TargetPath='{hedef}';"
            f"$k.Arguments='{arguman}';"
            f"$k.WorkingDirectory='{hedef.parent if db.EXE_MI else db.KOK}';"
            + (f"$k.IconLocation='{ikon}';" if ikon.exists() else "")
            + "$k.Save();"
            "Move-Item -LiteralPath $g -Destination (Join-Path $m 'Kurye Hakediş.lnk') -Force")
        try:
            subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", komut],
                           check=True, capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
        except (subprocess.CalledProcessError, OSError) as hataNesnesi:
            hata(self, "Kısayol oluşturulamadı", str(hataNesnesi))
            return
        bilgi(self, "Kısayol", "Masaüstüne 'Kurye Hakediş' kısayolu oluşturuldu.")
