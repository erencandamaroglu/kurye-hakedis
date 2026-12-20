"""KuryeHakedis.exe üretir: baslat.bat'ın yaptığı işi yapan küçük açıcı.

    python exe/olustur.py

Windows ile gelen C# derleyicisini kullanır. Exe tek başına çalışmaz; app ve python klasörlerinin yanında durur.
İmzasız olduğu için Windows Defender engelleyebilir, bu yüzden GitHub'a gönderilmez (bkz. hafiza/05).
"""
import os
import subprocess
import sys
from pathlib import Path

BURASI = Path(__file__).resolve().parent
KOK = BURASI.parent
HEDEF = KOK / "KuryeHakedis.exe"
DERLEYICI = Path(os.environ["WINDIR"]) / "Microsoft.NET" / "Framework64" / "v4.0.30319" / "csc.exe"


def main():
    if not DERLEYICI.is_file():
        sys.exit(f"C# derleyicisi bulunamadı: {DERLEYICI}")
    sonuc = subprocess.run([str(DERLEYICI), "/nologo", "/target:winexe", "/platform:x64", "/optimize+", "/codepage:65001",
                            f"/win32icon:{KOK / 'app' / 'ikon.ico'}", "/reference:System.Windows.Forms.dll",
                            f"/out:{HEDEF}", str(BURASI / "baslatici.cs")])
    if sonuc.returncode:
        sys.exit("Exe derlenemedi.")
    print(f"Hazır: {HEDEF}  ({HEDEF.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
