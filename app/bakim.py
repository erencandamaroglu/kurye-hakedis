"""Komut satırı bakım işleri (guncelle.bat kullanır).

    python app\\bakim.py yedekle
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import veritabani as db  # noqa: E402


def yedekle():
    if not db.DB_YOLU.exists():
        print("      Henuz veri yok, yedek atlandi.")
        return
    db.baglan()
    yol = db.yedekle("guncelleme-oncesi")
    db.kapat()
    print(f"      Yedek alindi: veri\\yedek\\{yol.name}")


if __name__ == "__main__":
    komut = sys.argv[1] if len(sys.argv) > 1 else ""
    if komut == "yedekle":
        yedekle()
    else:
        print(__doc__)
