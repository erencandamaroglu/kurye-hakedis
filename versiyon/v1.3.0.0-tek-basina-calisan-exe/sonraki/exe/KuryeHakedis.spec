# PyInstaller tarifi. Doğrudan değil, "python exe/olustur.py" ile çalıştırın.
import os
import sys

sys.path.insert(0, SPECPATH)
from olustur import HARIC, QT_MODULLERI, standartKutuphane

APP = os.path.join(os.path.dirname(SPECPATH), "app")

a = Analysis([os.path.join(SPECPATH, "baslat.py")], pathex=[APP],
             datas=[(os.path.join(APP, ad), ".") for ad in ("surum.json", "ikon.ico")],
             hiddenimports=["main", *QT_MODULLERI, *standartKutuphane()], excludes=list(HARIC))


def gerekli(hedef):
    """Kullanılmayan büyük Qt dosyaları: yazılım OpenGL'i, PDF görüntüleyici, diğer dillerin çevirileri."""
    ad = hedef.replace("\\", "/")
    if "/translations/" in ad:
        return ad.endswith("qtbase_tr.qm")
    return not ad.endswith(("opengl32sw.dll", "Qt6Pdf.dll"))


exe = EXE(PYZ(a.pure), a.scripts, [x for x in a.binaries if gerekli(x[0])], [x for x in a.datas if gerekli(x[0])],
          name="KuryeHakedis", console=False, upx=False, icon=os.path.join(APP, "ikon.ico"),
          version=os.environ["KURYE_SURUM_DOSYASI"])
