# Derleme:  pip install pyinstaller -r requirements.txt
#           pyinstaller KuryeHakedis.spec   ->  dist/KuryeHakedis klasörü
# Tek dosyalık (onefile) derlemeyi Windows Defender yanlışlıkla zararlı saydığı için klasör tipi kullanılır.
from PyInstaller.utils.win32.versioninfo import (FixedFileInfo, StringFileInfo, StringStruct, StringTable,
                                                 VarFileInfo, VarStruct, VSVersionInfo)

a = Analysis(["app/main.py"], pathex=["app"], excludes=["tkinter", "numpy", "PIL", "lxml"])
# Yazılımsal OpenGL (20 MB) bu programda kullanılmıyor
a.binaries = [b for b in a.binaries if "opengl32sw" not in b[0].lower()]
pyz = PYZ(a.pure)

surum = VSVersionInfo(
    ffi=FixedFileInfo(filevers=(1, 0, 0, 0), prodvers=(1, 0, 0, 0)),
    kids=[
        StringFileInfo([StringTable("041F04B0", [
            StringStruct("FileDescription", "Kurye Hakediş"),
            StringStruct("ProductName", "Kurye Hakediş"),
            StringStruct("FileVersion", "1.0.0"),
            StringStruct("ProductVersion", "1.0.0"),
            StringStruct("OriginalFilename", "KuryeHakedis.exe"),
        ])]),
        VarFileInfo([VarStruct("Translation", [0x041F, 1200])]),
    ],
)

exe = EXE(pyz, a.scripts, exclude_binaries=True, name="KuryeHakedis", icon="app/ikon.ico",
          version=surum, console=False, upx=False)
coll = COLLECT(exe, a.binaries, a.datas, name="KuryeHakedis", upx=False)
