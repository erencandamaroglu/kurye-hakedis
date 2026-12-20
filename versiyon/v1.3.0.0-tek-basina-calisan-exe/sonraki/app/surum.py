"""Program sürümü. surum.json'u versiyon/versiyon.py üretir; burası yalnızca okur."""
import json
from pathlib import Path

# Python paketleri değişirse artırılır; o zaman exe yeniden üretilir, kullanıcı ZIP'i veya exe'yi yeniden indirir
PAKET = 1

try:
    _bilgi = json.loads(Path(__file__).with_name("surum.json").read_text("utf-8"))
except (OSError, ValueError):
    _bilgi = {"surum": "0.0.0.0", "gecmis": []}

SURUM = _bilgi["surum"]
GECMIS = _bilgi["gecmis"]       # kullanıcıya gösterilen sürümler, en yeni üstte


def parcala(metin):
    """'1.2' -> (1, 2, 0, 0); karşılaştırma için. Sayı değilse ValueError."""
    return tuple(([int(parca) for parca in metin.split(".")] + [0] * 4)[:4])


def gecmisMetni(gecmis):
    return "\n".join(f"• {kayit['detay'] or kayit['baslik']}" for kayit in gecmis)
