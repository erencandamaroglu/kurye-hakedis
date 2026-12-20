"""Tek başına çalışan KuryeHakedis.exe'yi üretir ve sınar.

    pip install PyQt6 pyinstaller==6.22.3
    python exe/olustur.py

Her sürümde GEREKMEZ: exe'yi kullananlar yeni sürümü Güncelle düğmesiyle alır. Yalnızca surum.py → PAKET artınca
(yeni PyQt6 modülü, yeni Python) veya exe/baslat.py değişince üretin. İmzasız exe'yi Defender engelleyebilir (hafiza/05).
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BURASI = Path(__file__).resolve().parent
KOK = BURASI.parent
HEDEF = KOK / "KuryeHakedis.exe"

# Programın kullanabileceği parçalar. Güncellemeyle gelen kod burada olmayan bir modülü kullanırsa exe açılmaz;
# testler/test_exe.py bunu denetler. Standart kütüphanenin geri kalanı bu yüzden exe'ye tam girer.
QT_MODULLERI = ("PyQt6.QtCore", "PyQt6.QtGui", "PyQt6.QtWidgets", "PyQt6.QtPrintSupport")
HARIC = ("tkinter", "turtle", "turtledemo", "idlelib", "lib2to3", "test", "ensurepip", "venv", "distutils", "pydoc",
         "pydoc_data", "antigravity", "this", "PIL", "numpy", "lxml")

SURUM_BILGISI = """VSVersionInfo(
  ffi=FixedFileInfo(filevers={dortlu}, prodvers={dortlu}, mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0),
  kids=[StringFileInfo([StringTable('041F04B0', [
      StringStruct('FileDescription', 'Kurye Hakediş'), StringStruct('ProductName', 'Kurye Hakediş'),
      StringStruct('FileVersion', '{surum}'), StringStruct('ProductVersion', '{surum}'),
      StringStruct('OriginalFilename', 'KuryeHakedis.exe')])]),
    VarFileInfo([VarStruct('Translation', [0x041F, 1200])])])
"""


def standartKutuphane():
    return sorted(ad for ad in sys.stdlib_module_names if not ad.startswith("_") and ad not in HARIC)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    surum = json.loads((KOK / "app" / "surum.json").read_text("utf-8"))["surum"]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as gecici:
        surumDosyasi = Path(gecici) / "surum_bilgisi.txt"
        surumDosyasi.write_text(
            SURUM_BILGISI.format(dortlu=tuple(int(p) for p in surum.split(".")), surum=surum), "utf-8")
        subprocess.run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--log-level", "ERROR",
                        "--distpath", gecici, "--workpath", str(Path(gecici) / "ara"), str(BURASI / "KuryeHakedis.spec")],
                       env=os.environ | {"KURYE_SURUM_DOSYASI": str(surumDosyasi)}, check=True)
        yeni = Path(gecici) / HEDEF.name
        sonuc = subprocess.run([str(yeni), "--sinama"], timeout=180, env=os.environ | {"QT_QPA_PLATFORM": "offscreen"})
        if sonuc.returncode:
            sys.exit(f"Exe sınamadan geçemedi (çıkış kodu {sonuc.returncode}); eski exe duruyor.")
        shutil.copyfile(yeni, HEDEF)
    print(f"Sınamadan geçti: {HEDEF}\nSürüm {surum}  ·  {HEDEF.stat().st_size / 1048576:.1f} MB  ·  "
          f"SHA-256 {hashlib.sha256(HEDEF.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
